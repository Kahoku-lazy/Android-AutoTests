from __future__ import annotations

import os
import secrets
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
from utils.logs import backend_log

__all__ = [
    "AssistantRoleMissingError",
    "cancel_thread",
    "create_thread",
    "delete_thread",
    "get_thread",
    "is_safe_report_id",
    "list_messages",
    "list_threads",
    "message_rows",
    "queue_turn",
    "rename_thread",
    "send_message",
    "sweep_stale_running",
]

HEARTBEAT_SECONDS = 15
STALE_SECONDS = HEARTBEAT_SECONDS * 3
_INSTANCE_ID = f"{socket.gethostname()}:{os.getpid()}:{secrets.token_hex(3)}"
_heartbeat_timers: dict[str, threading.Timer] = {}


def _local_iso(value) -> str:
    if value is None:
        return ""
    zone = ZoneInfo(settings.TIME_ZONE)
    if timezone.is_naive(value):
        value = value.replace(tzinfo=zone)
    return value.astimezone(zone).isoformat()


def new_thread_fields(assistant_id: str, user_id: str = "") -> dict:
    return {
        "thread_id": secrets.token_hex(8),
        "assistant_id": assistant_id,
        "user_id": str(user_id or ""),
        "status": AIAssistantThread.STATUS_IDLE,
    }


def list_threads(assistant_id: str):
    return AIAssistantThread.objects.filter(assistant_id=assistant_id).order_by(
        "-created_at", "-id"
    )


def get_thread(thread_id: str) -> AIAssistantThread | None:
    return AIAssistantThread.objects.filter(thread_id=thread_id).first()


def thread_log_dir(assistant_id: str, thread_id: str):
    from engines.backend_bridge.reports import ASSISTANT_LOG_ROOT

    return ASSISTANT_LOG_ROOT / assistant_id / thread_id


def is_safe_report_id(report_id: str) -> bool:
    if not report_id:
        return False
    stamp = Path(report_id).name
    return bool(stamp) and stamp not in {".", ".."} and stamp == report_id


def resolve_thread_report(thread: AIAssistantThread, report_id: str):
    if not is_safe_report_id(report_id):
        return None
    stamp = Path(report_id).name
    root = thread_log_dir(thread.assistant_id, thread.thread_id).resolve()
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


def message_rows(thread: AIAssistantThread) -> list[dict]:
    rows = []
    for item in thread.messages.prefetch_related("attachments").order_by("id"):
        rows.append(
            {
                "role": item.role,
                "content": item.content,
                "created_at": _local_iso(item.created_at),
                "attachments": [attachment_row(one) for one in item.attachments.all()],
            }
        )
    return rows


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

    close_old_connections()
    try:
        updated = AIAssistantThread.objects.filter(
            thread_id=thread_id,
            status=AIAssistantThread.STATUS_RUNNING,
        ).update(heartbeat_at=timezone.now())
    except Exception:  # noqa: BLE001 - 心跳失败只记日志，不打断轮次
        backend_log.exception("assistant heartbeat failed thread=%s", thread_id)
        updated = 0
    if not updated:
        _heartbeat_timers.pop(thread_id, None)
        return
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
    snapshot = thread.snapshot if isinstance(thread.snapshot, dict) else {}
    report_title = (thread.title or "").strip()
    if not report_title:
        report_title = (
            AIAssistant.objects.filter(assistant_id=thread.assistant_id)
            .values_list("display_name", flat=True)
            .first()
            or ""
        )
    try:
        reply, report_id, usages, model = run_in_loop(
            _turn(
                thread.thread_id,
                user_text,
                assistant_id=thread.assistant_id,
                snapshot=snapshot,
                report_title=report_title,
            )
        )
        _record_chat_usages(thread.thread_id, usages, model)
        finish_message(thread, reply, status=AIAssistantThread.STATUS_DONE, report_id=report_id)
    except RunCancelled:
        finish_message(thread, "已取消", status=AIAssistantThread.STATUS_CANCELLED)
    except Exception as exc:
        finish_message(thread, f"执行异常: {exc}", status=AIAssistantThread.STATUS_INTERRUPTED)
    finally:
        stop_heartbeat(thread_id)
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
) -> tuple[str, str, list, str]:
    from asgiref.sync import sync_to_async

    from backend.shared.users import is_assistant_author
    from engines.backend_bridge.agents.thread_run import thread_agent, thread_observer

    user_id = str(snapshot.get("user_id") or "")
    is_admin = await sync_to_async(is_assistant_author, thread_sensitive=True)(user_id)
    agent = await thread_agent(
        thread_id,
        snapshot,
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


async def _reply(
    agent: object,
    content: str,
    *,
    assistant_id: str,
    thread_id: str,
    snapshot: dict | None = None,
    observer: object | None = None,
    report_title: str = "",
) -> tuple[str, str, list, str]:
    import time

    from agentscope.message import UserMsg

    from engines.ae_harness.event import (
        AgentEventRecorder,
        AlignedReportRenderer,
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
    recorder.begin(content)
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
    try:
        async for event in agent.reply_stream(UserMsg(name="user", content=content)):
            recorder.on_event(event)
            raw.feed(event)
            aligned.feed(event)
    finally:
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
        AlignedReportRenderer().save(aligned.document, record.html_path)
    usages = [item.as_dict() for item in record.usages]
    model = str(getattr(getattr(agent, "model", None), "model", "") or "")
    return record.final_text or "", record.html_path.parent.name, usages, model


def send_message(
    thread: AIAssistantThread, content: str, attachment_ids: list[int] | None = None
) -> AIAssistantMessage:
    if not thread.snapshot:
        card = AIAssistant.objects.filter(assistant_id=thread.assistant_id).first()
        if card is None:
            raise AssistantRoleMissingError("助手不存在")
        thread.snapshot = _snapshot_for(card)
        thread.snapshot["user_id"] = thread.user_id
    rows = claim_attachments(thread, attachment_ids or [])
    message = thread.messages.create(role=AIAssistantMessage.ROLE_USER, content=content)
    attach_to_message(rows, message)
    thread.status = AIAssistantThread.STATUS_RUNNING
    thread.owner_instance = _INSTANCE_ID
    thread.heartbeat_at = timezone.now()
    thread.save(
        update_fields=["snapshot", "status", "owner_instance", "heartbeat_at", "updated_at"]
    )
    queue_turn(thread)
    return message


def finish_message(
    thread: AIAssistantThread,
    content: str,
    *,
    status: str,
    report_id: str = "",
) -> None:
    if not AIAssistantThread.objects.filter(pk=thread.pk).exists():
        return
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content=content,
        report_id=report_id,
    )
    thread.status = status
    thread.save(update_fields=["status", "updated_at"])


def rename_thread(thread: AIAssistantThread, title: str) -> AIAssistantThread:
    thread.title = (title or "").strip()[:80]
    thread.save(update_fields=["title", "updated_at"])
    return thread


def delete_thread(thread: AIAssistantThread) -> None:
    thread_id = thread.thread_id
    thread.delete()
    remove_thread_files(thread_id)


def cancel_thread(thread: AIAssistantThread) -> bool:
    if thread.status != AIAssistantThread.STATUS_RUNNING:
        return False
    thread.status = AIAssistantThread.STATUS_CANCELLED
    thread.save(update_fields=["status", "updated_at"])
    return True


def sweep_stale_running(now=None) -> int:
    moment = now or timezone.now()
    cutoff = moment - timedelta(seconds=STALE_SECONDS)
    stale = AIAssistantThread.objects.filter(status=AIAssistantThread.STATUS_RUNNING).filter(
        Q(heartbeat_at__lt=cutoff) | Q(heartbeat_at__isnull=True, updated_at__lt=cutoff)
    )
    return int(stale.update(status=AIAssistantThread.STATUS_INTERRUPTED, updated_at=moment))
