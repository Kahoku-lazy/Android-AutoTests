from __future__ import annotations

import os
import secrets
import shutil
import socket
import threading

from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from backend.apps.ai_assistant.models import (
    AIAssistant,
    AIAssistantMessage,
    AIAssistantThread,
)
from backend.apps.ai_assistant.services.assistant_attachments import (
    attach_to_message,
    attachment_row,
    build_turn_input,
    claim_attachments,
    remove_thread_files,
)
from backend.apps.ai_assistant.services.assistant_cards import AssistantRoleMissingError
from backend.apps.ai_assistant.services.assistant_stream import (
    TurnStream,
    read_stream,
    read_turn_thinking,
    read_turn_tools,
)
from utils.logs import backend_log

__all__ = [
    "AssistantRoleMissingError",
    "cancel_thread",
    "create_thread",
    "delete_thread",
    "interrupt_if_stale",
    "get_thread",
    "is_safe_report_id",
    "list_messages",
    "message_rows",
    "queue_turn",
    "remove_thread_logs",
    "rename_thread",
    "send_message",
    "sweep_stale_running",
    "ThreadBusyError",
]

HEARTBEAT_SECONDS = 5
STALE_SECONDS = HEARTBEAT_SECONDS * 3


class ThreadBusyError(ValueError):
    pass


_INSTANCE_ID = f"{socket.gethostname()}:{os.getpid()}:{secrets.token_hex(3)}"
_heartbeat_timers: dict[str, threading.Timer] = {}


def _local_iso(value) -> str:
    if value is None:
        return ""
    zone = ZoneInfo(settings.TIME_ZONE)
    if timezone.is_naive(value):
        value = value.replace(tzinfo=zone)
    return value.astimezone(zone).isoformat()


def new_thread_fields(assistant_id: str = "", user_id: str = "") -> dict:
    return {
        "thread_id": secrets.token_hex(8),
        "assistant_id": assistant_id,
        "user_id": str(user_id or ""),
        "status": AIAssistantThread.STATUS_IDLE,
    }


def list_sessions(
    user_id: str,
    *,
    include_closed: bool = False,
    query: str = "",
    limit: int = 0,
    offset: int = 0,
):
    queryset = AIAssistantThread.objects.all()
    if not include_closed:
        queryset = queryset.filter(closed_at__isnull=True)
    if user_id:
        queryset = queryset.filter(user_id=str(user_id))
    keyword = str(query or "").strip()
    if keyword:
        assistant_ids = AIAssistant.objects.filter(display_name__icontains=keyword).values_list(
            "assistant_id", flat=True
        )
        queryset = queryset.filter(Q(title__icontains=keyword) | Q(assistant_id__in=assistant_ids))
    queryset = queryset.order_by("-updated_at", "-id")
    if limit:
        queryset = queryset[offset : offset + limit]
    return queryset


def get_thread(thread_id: str) -> AIAssistantThread | None:
    return AIAssistantThread.objects.filter(thread_id=thread_id).first()


def thread_log_dir(assistant_id: str, thread_id: str):
    from engines.backend_bridge.reports import ASSISTANT_LOG_ROOT

    return ASSISTANT_LOG_ROOT / assistant_id / thread_id


def remove_thread_logs(assistant_id: str, thread_id: str) -> None:
    folder = thread_log_dir(assistant_id, thread_id)
    if not folder.is_dir():
        return
    try:
        shutil.rmtree(folder)
    except OSError:
        backend_log.warning("assistant log dir cleanup failed: %s", folder)


def is_safe_report_id(report_id: str) -> bool:
    if not report_id:
        return False
    stamp = Path(report_id).name
    return bool(stamp) and stamp not in {".", ".."} and stamp == report_id


def resolve_thread_report(thread: AIAssistantThread, report_id: str, assistant_id: str = ""):
    if not is_safe_report_id(report_id):
        return None
    stamp = Path(report_id).name
    target = str(assistant_id or "")
    if not target:
        row = thread.messages.filter(report_id=report_id).first()
        target = str(row.assistant_id if row is not None else thread.assistant_id)
    root = thread_log_dir(target or thread.assistant_id, thread.thread_id).resolve()
    folder = (root / stamp).resolve()
    if root not in folder.parents:
        return None
    matches = list(folder.glob("*.html"))
    return matches[0] if matches else None


def list_thread_logs(thread: AIAssistantThread) -> list[dict]:
    rows = []
    writing = thread.status == AIAssistantThread.STATUS_RUNNING
    for message in thread.messages.filter(role=AIAssistantMessage.ROLE_ASSISTANT).order_by("id"):
        if not message.report_id:
            continue
        rows.append(
            {
                "report_id": message.report_id,
                "assistant_id": message.assistant_id or thread.assistant_id,
                "summary": message.content[:80],
                "created_at": _local_iso(message.created_at),
                "writing": False,
            }
        )
    if writing:
        rows.append({"report_id": "", "summary": "还在写", "created_at": "", "writing": True})
    return rows


def list_messages(thread: AIAssistantThread):
    return thread.messages.order_by("id")


def history_rows(thread: AIAssistantThread, before_id: int, limit: int = 40) -> list[dict]:
    rows = list(
        thread.messages.filter(id__lt=before_id).exclude(role="system").order_by("-id")[:limit]
    )
    names = dict(
        AIAssistant.objects.filter(
            assistant_id__in={row.assistant_id for row in rows if row.assistant_id}
        ).values_list("assistant_id", "display_name")
    )
    return [
        {
            "role": row.role,
            "content": row.content,
            "assistant_id": row.assistant_id or thread.assistant_id,
            "assistant_name": names.get(row.assistant_id) or "assistant",
        }
        for row in reversed(rows)
    ]


def _message_row(thread: AIAssistantThread, item: AIAssistantMessage) -> dict:
    return {
        "id": item.id,
        "role": item.role,
        "content": item.content,
        "assistant_id": item.assistant_id or thread.assistant_id,
        "report_id": item.report_id,
        "thinking": (
            read_turn_thinking(
                thread,
                item.assistant_id or thread.assistant_id,
                item.report_id,
            )
            if item.role == AIAssistantMessage.ROLE_ASSISTANT
            else ""
        ),
        "tools": (
            read_turn_tools(
                thread,
                item.assistant_id or thread.assistant_id,
                item.report_id,
            )
            if item.role == AIAssistantMessage.ROLE_ASSISTANT
            else []
        ),
        "created_at": _local_iso(item.created_at),
        "attachments": [
            attachment_row(one, inline_thumb=False, thread_id=thread.thread_id)
            for one in item.attachments.all()
        ],
    }


def message_rows(thread: AIAssistantThread) -> list[dict]:
    return [
        _message_row(thread, item)
        for item in thread.messages.prefetch_related("attachments").order_by("id")
    ]


def message_page(thread: AIAssistantThread, *, before: int = 0, limit: int = 50) -> dict:
    queryset = thread.messages.prefetch_related("attachments").order_by("-id")
    if before:
        queryset = queryset.filter(id__lt=before)
    rows = list(queryset[: limit + 1])
    has_more = len(rows) > limit
    rows = rows[:limit]
    return {
        "messages": [_message_row(thread, item) for item in reversed(rows)],
        "has_more": has_more,
        "next_before": rows[-1].id if rows else 0,
    }


def _snapshot_for(card: AIAssistant) -> dict:
    if card.release_state != "published":
        raise AssistantRoleMissingError("助手尚未发布")
    if not card.model_config_id:
        raise AssistantRoleMissingError("助手没有模型配置")
    from backend.apps.model_config import api as model_config_api

    try:
        config = model_config_api.get_model_config(card.model_config_id)
    except LookupError as exc:
        raise AssistantRoleMissingError("助手模型配置不存在") from exc
    return {
        "name": card.display_name,
        "role_name": card.agent_kind,
        "agent_kind": card.agent_kind,
        "provider": config.provider,
        "api_key_env": config.api_key_env,
        "model_name": config.model_name,
        "base_url": config.base_url,
        "system_prompt": card.system_prompt,
        "tools": list(card.tools or []),
        "skills": list(card.skills or []),
    }


def _beat(thread_id: str) -> None:
    from django.db import close_old_connections

    from engines.backend_bridge.agents.thread_run import request_thread_cancel

    close_old_connections()
    try:
        row = (
            AIAssistantThread.objects.filter(thread_id=thread_id)
            .values("status", "cancel_requested_at")
            .first()
        )
        if row is None:
            _heartbeat_timers.pop(thread_id, None)
            return
        if row["cancel_requested_at"] is not None:
            request_thread_cancel(thread_id)
            _heartbeat_timers.pop(thread_id, None)
            return
        if row["status"] != AIAssistantThread.STATUS_RUNNING:
            _heartbeat_timers.pop(thread_id, None)
            return
        AIAssistantThread.objects.filter(
            thread_id=thread_id,
            status=AIAssistantThread.STATUS_RUNNING,
        ).update(heartbeat_at=timezone.now())
    except Exception:  # noqa: BLE001 - 心跳失败只记日志，不打断轮次
        backend_log.exception("assistant heartbeat failed thread=%s", thread_id)
    timer = threading.Timer(HEARTBEAT_SECONDS, _beat, args=(thread_id,))
    timer.daemon = True
    _heartbeat_timers[thread_id] = timer
    timer.start()


def start_heartbeat(thread_id: str) -> None:
    stop_heartbeat(thread_id)
    timer = threading.Timer(HEARTBEAT_SECONDS, _beat, args=(thread_id,))
    timer.daemon = True
    _heartbeat_timers[thread_id] = timer
    timer.start()


def stop_heartbeat(thread_id: str) -> None:
    timer = _heartbeat_timers.pop(thread_id, None)
    if timer is not None:
        timer.cancel()


def queue_turn(thread: AIAssistantThread) -> None:
    import sys

    if getattr(settings, "TESTING", False) or "pytest" in sys.modules:
        return
    threading.Thread(
        target=_run_turn,
        args=(thread.thread_id,),
        daemon=True,
        name=f"assistant-{thread.thread_id}",
    ).start()


def _run_turn(thread_id: str) -> None:
    from django.db import close_old_connections

    from backend.apps.ai_assistant.services.agent_loop import run_in_loop
    from engines.ae_harness.middleware.control import RunCancelled

    close_old_connections()
    thread = get_thread(thread_id)
    if thread is None or thread.status != AIAssistantThread.STATUS_RUNNING:
        return
    start_heartbeat(thread_id)
    user_text = ""
    last_user = (
        thread.messages.filter(role=AIAssistantMessage.ROLE_USER)
        .order_by("-id")
        .prefetch_related("attachments")
        .first()
    )
    if last_user is not None:
        user_text = build_turn_input(last_user.content, list(last_user.attachments.all()))
    turn_assistant_id = (
        (last_user.assistant_id if last_user is not None else "") or thread.assistant_id or ""
    )
    snapshot = (last_user.snapshot if last_user is not None else None) or thread.snapshot or {}
    if not isinstance(snapshot, dict):
        snapshot = {}
    history = history_rows(thread, last_user.id) if last_user is not None else []
    report_title = (thread.title or "").strip()
    if not report_title:
        report_title = str(snapshot.get("name") or "")
    report_holder: dict[str, str] = {}
    try:
        reply, report_id, usages, model = run_in_loop(
            _turn(
                thread.thread_id,
                user_text,
                assistant_id=turn_assistant_id,
                snapshot=snapshot,
                report_title=report_title,
                report_holder=report_holder,
                history=history,
            )
        )
        _record_chat_usages(thread.thread_id, usages, model)
        finish_message(
            thread,
            reply,
            status=AIAssistantThread.STATUS_DONE,
            report_id=report_id,
            assistant_id=turn_assistant_id,
        )
    except RunCancelled:
        finish_message(
            thread,
            "已取消",
            status=AIAssistantThread.STATUS_CANCELLED,
            report_id=report_holder.get("report_id", ""),
            assistant_id=turn_assistant_id,
        )
    except Exception as exc:
        finish_message(
            thread,
            f"执行异常: {exc}",
            status=AIAssistantThread.STATUS_INTERRUPTED,
            report_id=report_holder.get("report_id", ""),
            assistant_id=turn_assistant_id,
        )
    finally:
        stop_heartbeat(thread_id)
        if not AIAssistantThread.objects.filter(thread_id=thread_id).exists():
            remove_thread_logs(thread.assistant_id, thread_id)
        close_old_connections()


class _DevicePort:
    def __init__(self, user_id: str) -> None:
        self.user_id = str(user_id or "")

    async def _list_devices(self) -> dict:
        from asgiref.sync import sync_to_async

        from backend.apps.device_pool.api import list_devices

        return await sync_to_async(list_devices, thread_sensitive=True)(self.user_id)

    async def _connect_lan(self, addr: str, pair_port: str, pair_code: str) -> dict:
        from asgiref.sync import sync_to_async

        from backend.apps.device_pool.api import scan_and_register

        return await sync_to_async(scan_and_register, thread_sensitive=True)(
            addr, self.user_id, pair_port=pair_port, pair_code=pair_code
        )

    async def _disconnect_lan(self, serial: str) -> None:
        from asgiref.sync import sync_to_async

        from backend.apps.device_pool.api import disconnect_device

        await sync_to_async(disconnect_device, thread_sensitive=True)(serial)

    async def _activate(self, serial: str) -> str:
        from asgiref.sync import sync_to_async

        from backend.apps.device_pool.api import activate_device

        return await sync_to_async(activate_device, thread_sensitive=True)(serial, self.user_id)


async def _turn(
    thread_id: str,
    user_text: str,
    *,
    assistant_id: str,
    snapshot: dict,
    report_title: str = "",
    report_holder: dict | None = None,
    history: list[dict] | None = None,
) -> tuple[str, str, list, str]:
    from asgiref.sync import sync_to_async

    from backend.shared.users import is_assistant_author
    from engines.backend_bridge.agents.thread_run import thread_agent, thread_observer

    user_id = str(snapshot.get("user_id") or "")
    is_admin = await sync_to_async(is_assistant_author, thread_sensitive=True)(user_id)
    agent = await thread_agent(
        thread_id,
        snapshot,
        assistant_id=assistant_id,
        device_port=_DevicePort(user_id),
        is_admin=is_admin,
    )
    return await _reply(
        agent,
        user_text,
        assistant_id=assistant_id,
        thread_id=thread_id,
        snapshot=snapshot,
        observer=thread_observer(thread_id),
        report_title=report_title,
        report_holder=report_holder,
        history=history,
    )


def _record_chat_usages(thread_id: str, usages: list, model: str) -> None:
    from backend.apps.usage_ledger.api import record_run_usages
    from utils.logs import backend_log

    try:
        record_run_usages(usages, execution_id=thread_id, model=model, source="chat")
    except Exception:
        backend_log.exception("chat usage ledger write failed thread=%s", thread_id)


async def _dump_meta(
    agent: object, content: str, *, assistant_id: str, thread_id: str, snapshot: dict
) -> dict:
    model = getattr(agent, "model", None)
    try:
        schemas = await agent.toolkit.get_tool_schemas()
    except Exception:  # noqa: BLE001 - 调试清单取不到不影响这一轮对话
        schemas = []
    return {
        "assistant_id": assistant_id,
        "thread_id": thread_id,
        "agent": str(getattr(agent, "name", "") or ""),
        "role_name": str(snapshot.get("role_name") or ""),
        "model": str(getattr(model, "model", "") or ""),
        "provider": str(snapshot.get("provider") or ""),
        "base_url": str(snapshot.get("base_url") or ""),
        "api_key_env": str(snapshot.get("api_key_env") or ""),
        "system_prompt": str(snapshot.get("system_prompt") or ""),
        "tool_schemas": schemas,
        "input": content,
    }


def _dump_end(record: object, raw_path) -> dict:
    return {
        "cost_s": record.cost_s,
        "final_text": record.final_text,
        "summary": record.summary,
        "usages": [item.as_dict() for item in record.usages],
        "log_path": record.log_path.as_posix(),
        "html_path": record.html_path.as_posix(),
        "raw_path": raw_path.as_posix(),
    }


def read_thread_stream(thread: AIAssistantThread, after: int = 0) -> tuple[list[dict], int]:
    return read_stream(thread, after)


async def _reply(
    agent: object,
    content: str,
    *,
    assistant_id: str,
    thread_id: str,
    snapshot: dict | None = None,
    observer: object | None = None,
    report_title: str = "",
    report_holder: dict | None = None,
    history: list[dict] | None = None,
) -> tuple[str, str, list, str]:
    import time

    from agentscope.message import UserMsg

    from engines.ae_harness.event import (
        AgentEventRecorder,
        AlignedRun,
        RawEventDump,
    )
    from engines.backend_bridge.reports import ASSISTANT_LOG_ROOT

    binding = dict(snapshot or {})
    role = str(getattr(agent, "name", "assistant") or "assistant")
    model_name = str(binding.get("model_name") or "")
    root = ASSISTANT_LOG_ROOT / assistant_id / thread_id
    recorder = AgentEventRecorder(
        root,
        role,
        api_key_env=str(binding.get("api_key_env") or ""),
        role_models={role: model_name} if model_name else None,
    )
    if history and hasattr(agent, "state"):
        from agentscope.message import AssistantMsg, UserMsg

        agent.state.context = [
            UserMsg(name="user", content=row["content"])
            if row["role"] == "user"
            else AssistantMsg(name=row.get("assistant_name") or "assistant", content=row["content"])
            for row in history
        ]
    recorder.begin(content)
    if report_holder is not None:
        report_holder["report_id"] = recorder.html_path.parent.name
    stream = TurnStream(recorder.html_path.parent / "stream.jsonl")
    stream.emit(
        "start",
        assistant_id=assistant_id,
        model=str(binding.get("model_name") or ""),
    )
    meta = await _dump_meta(
        agent,
        content,
        assistant_id=assistant_id,
        thread_id=thread_id,
        snapshot=binding,
    )
    raw = RawEventDump(recorder.log_path.with_name(f"{recorder.log_path.stem}.raw.jsonl"))
    raw.begin(meta)
    aligned = AlignedRun(recorder.log_path.with_name(f"{recorder.log_path.stem}.aligned.json"))
    aligned.begin(
        {
            "role": role,
            "agent": meta["agent"],
            "model": meta["model"],
            "api_key_env": meta["api_key_env"],
            "assistant_id": assistant_id,
            "thread_id": thread_id,
            "report_title": report_title,
        },
        {
            "system_prompt": meta["system_prompt"],
            "tool_schemas": meta["tool_schemas"],
            "user_message": content,
        },
    )
    if observer is not None:
        observer.attach(aligned.observe)
    started = time.perf_counter()
    error_text = ""
    cancelled = False
    try:
        async for event in agent.reply_stream(UserMsg(name="user", content=content)):
            kind = type(event).__name__
            if kind == "TextBlockDeltaEvent":
                stream.emit("delta", text=str(event.delta))
            elif kind == "ThinkingBlockDeltaEvent":
                stream.emit("thinking", text=str(event.delta))
            elif kind == "ToolCallStartEvent":
                stream.emit("tool", name=str(event.tool_call_name), state="start")
            elif kind == "ToolResultEndEvent":
                stream.emit(
                    "tool",
                    name=str(getattr(event, "tool_call_name", "") or ""),
                    state=str(getattr(event, "state", "") or "success"),
                )
            recorder.on_event(event)
            raw.feed(event)
            aligned.feed(event)
    except BaseException as exc:
        cancelled = type(exc).__name__ == "RunCancelled"
        error_text = str(exc)
        raise
    finally:
        stream.finish(
            "cancelled" if cancelled else ("interrupted" if error_text else "done"),
            report_id=recorder.html_path.parent.name,
            message=error_text,
        )
        record = recorder.finish(round(time.perf_counter() - started, 2))
        raw.end(_dump_end(record, raw.path))
        raw.close()
        aligned.end(
            {
                "cost_s": record.cost_s,
                "final_text": record.final_text,
                "tokens": record.summary.get("tokens", {}),
                "usages": [item.as_dict() for item in record.usages],
                "log_path": record.log_path.as_posix(),
                "html_path": record.html_path.as_posix(),
                "raw_path": raw.path.as_posix(),
                "aligned_path": aligned.path.as_posix(),
            }
        )
    usages = [item.as_dict() for item in record.usages]
    model = str(getattr(getattr(agent, "model", None), "model", "") or "")
    return record.final_text or "", record.html_path.parent.name, usages, model


def _assert_owner(thread: AIAssistantThread, user_id: str) -> None:
    owner = str(thread.user_id or "")
    if user_id and owner and owner != str(user_id):
        raise PermissionError("对话栏不属于当前用户")


def send_message(
    thread: AIAssistantThread,
    content: str,
    attachment_ids: list[int] | None = None,
    *,
    user_id: str = "",
    assistant_id: str = "",
) -> AIAssistantMessage:
    from django.db import transaction

    from engines.backend_bridge.agents.thread_run import thread_cancel_token

    _assert_owner(thread, user_id)
    target_id = str(assistant_id or thread.assistant_id or "").strip()
    if not target_id:
        raise AssistantRoleMissingError("先选择一位助手")
    card = AIAssistant.objects.filter(assistant_id=target_id).first()
    if card is None:
        raise AssistantRoleMissingError("助手不存在")
    snapshot = _snapshot_for(card)
    snapshot["user_id"] = str(user_id or thread.user_id or "")
    moment = timezone.now()
    with transaction.atomic():
        claimed = (
            AIAssistantThread.objects.filter(pk=thread.pk)
            .exclude(status=AIAssistantThread.STATUS_RUNNING)
            .update(
                status=AIAssistantThread.STATUS_RUNNING,
                owner_instance=_INSTANCE_ID,
                heartbeat_at=moment,
                cancel_requested_at=None,
                updated_at=moment,
            )
        )
        if not claimed:
            raise ThreadBusyError("这一轮还在跑")
        thread.status = AIAssistantThread.STATUS_RUNNING
        thread.owner_instance = _INSTANCE_ID
        thread.heartbeat_at = moment
        thread.cancel_requested_at = None
        thread.assistant_id = target_id
        thread.snapshot = snapshot
        rows = claim_attachments(thread, attachment_ids or [])
        message = thread.messages.create(
            role=AIAssistantMessage.ROLE_USER,
            content=content,
            assistant_id=target_id,
            snapshot=snapshot,
        )
        attach_to_message(rows, message)
        thread.save(update_fields=["assistant_id", "snapshot", "updated_at"])
    thread_cancel_token(thread.thread_id).clear()
    queue_turn(thread)
    return message


def finish_message(
    thread: AIAssistantThread,
    content: str,
    *,
    status: str,
    report_id: str = "",
    assistant_id: str = "",
) -> None:
    current = AIAssistantThread.objects.filter(pk=thread.pk).values("cancel_requested_at").first()
    if current is None:
        return
    if current["cancel_requested_at"] is not None and status == AIAssistantThread.STATUS_DONE:
        status = AIAssistantThread.STATUS_CANCELLED
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content=content,
        report_id=report_id,
        assistant_id=str(assistant_id or thread.assistant_id or ""),
    )
    thread.status = status
    thread.save(update_fields=["status", "updated_at"])


def rename_thread(thread: AIAssistantThread, title: str) -> AIAssistantThread:
    thread.title = (title or "").strip()[:80]
    thread.save(update_fields=["title", "updated_at"])
    return thread


def delete_thread(thread: AIAssistantThread) -> None:
    from engines.backend_bridge.agents.thread_run import drop_thread

    thread_id = thread.thread_id
    assistant_id = thread.assistant_id
    thread.delete()
    remove_thread_files(thread_id)
    remove_thread_logs(assistant_id, thread_id)
    drop_thread(thread_id)


def interrupt_if_stale(thread: AIAssistantThread, now=None) -> bool:
    if thread.status != AIAssistantThread.STATUS_RUNNING:
        return False
    moment = now or timezone.now()
    cutoff = moment - timedelta(seconds=STALE_SECONDS)
    heartbeat = thread.heartbeat_at
    stale = (heartbeat is not None and heartbeat < cutoff) or (
        heartbeat is None and thread.updated_at < cutoff
    )
    if not stale:
        return False
    updated = AIAssistantThread.objects.filter(
        pk=thread.pk, status=AIAssistantThread.STATUS_RUNNING
    ).update(status=AIAssistantThread.STATUS_INTERRUPTED, updated_at=moment)
    if updated:
        thread.status = AIAssistantThread.STATUS_INTERRUPTED
        thread.updated_at = moment
    return bool(updated)


def cancel_thread(thread: AIAssistantThread) -> bool:
    from engines.backend_bridge.agents.thread_run import thread_cancel_token

    moment = timezone.now()
    updated = AIAssistantThread.objects.filter(
        pk=thread.pk, status=AIAssistantThread.STATUS_RUNNING
    ).update(
        status=AIAssistantThread.STATUS_CANCELLED,
        cancel_requested_at=moment,
        updated_at=moment,
    )
    if not updated:
        return False
    thread.status = AIAssistantThread.STATUS_CANCELLED
    thread.cancel_requested_at = moment
    thread.updated_at = moment
    thread_cancel_token(thread.thread_id).cancel("用户取消")
    return True


def sweep_stale_running(now=None) -> int:
    moment = now or timezone.now()
    cutoff = moment - timedelta(seconds=STALE_SECONDS)
    stale = AIAssistantThread.objects.filter(status=AIAssistantThread.STATUS_RUNNING).filter(
        Q(heartbeat_at__lt=cutoff) | Q(heartbeat_at__isnull=True, updated_at__lt=cutoff)
    )
    return int(stale.update(status=AIAssistantThread.STATUS_INTERRUPTED, updated_at=moment))
