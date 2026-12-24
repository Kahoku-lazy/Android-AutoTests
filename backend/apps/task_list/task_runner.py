from __future__ import annotations

import asyncio
import threading

from pathlib import Path

from django.db import close_old_connections

from backend.models.constants import TaskStatus
from engines.ae_harness.middleware.control import BudgetExceeded, RunCancelled
from utils.adb_keyboard import ensure_ready
from utils.logs import backend_log
from utils.model_provider import billing_provider_from_credential_type

from . import api
from .models import Task

RESULT_STATUS_MAP = {
    "success": TaskStatus.COMPLETED,
    "cancelled": TaskStatus.CANCELLED,
}

CANCEL_RELEASE_SECONDS = 60

REPORT_DOCUMENT_SUFFIX = ".report.json"

REPORT_LEGACY_SUFFIX = ".html"

_workers: dict[int, threading.Thread] = {}
_release_timers: dict[int, threading.Timer] = {}
_heartbeat_timers: dict[int, threading.Timer] = {}
HEARTBEAT_SECONDS = 15


def _failure_status(exc: Exception) -> str:
    if isinstance(exc, BudgetExceeded):
        return TaskStatus.INTERRUPTED
    return TaskStatus.FAILED


def _failure_kind(exc: Exception) -> str:
    if isinstance(exc, BudgetExceeded):
        return ""
    if type(exc).__name__ == "AdbError":
        return "device"
    if type(exc).__module__.startswith(("openai", "httpx")):
        return "provider"
    return "platform"


def _structured_tool_rejected(exc: Exception) -> bool:
    from engines.ae_harness.agents.models import is_thinking_tool_choice_rejection

    return is_thinking_tool_choice_rejection(exc)


def _failure_payload(
    exc: Exception,
    failed_steps: list | None = None,
    report_path=None,
) -> dict:
    if isinstance(exc, BudgetExceeded):
        return {"status": "interrupted", "cause": "budget", "reason": "运行超出预算"}
    kind = _failure_kind(exc)
    code = getattr(exc, "status_code", None)
    step_name = ""
    if kind == "provider" and code == 400 and _structured_tool_rejected(exc):
        reason = f"交卷轮被思考模式拒绝（{code}）"
        step_name = "交卷轮被拒绝"
    elif kind == "provider" and code:
        reason = f"模型拒绝（{code}）"
    elif kind == "provider":
        reason = "模型网关不可用"
    elif kind == "device":
        reason = "设备命令失败"
    else:
        reason = str(exc).strip() or f"平台执行错误（{type(exc).__name__}）"
    payload = {"status": "fail", "failure_kind": kind, "reason": reason, "summary": reason}
    payload["failed_steps"] = (
        list(failed_steps) if failed_steps else [api.category_step(kind, reason, name=step_name)]
    )
    payload["failed"] = [item["name"] for item in payload["failed_steps"]]
    payload.update(_report_locator(report_path))
    return payload


def _usage_totals(tokens: dict) -> dict:
    return {
        "input_tokens": int(tokens.get("input") or 0),
        "output_tokens": int(tokens.get("output") or 0),
        "cache_input_tokens": int(tokens.get("cache_hit") or 0),
        "models": {},
        "by_role": {},
    }


def _record_task_usages(usages: list, task_id: int, model: str = "") -> None:
    from backend.apps.usage_ledger.api import record_run_usages

    try:
        record_run_usages(
            usages,
            execution_id=str(task_id),
            model=model,
            source="task",
        )
    except Exception:
        backend_log.exception("usage ledger write failed task=%s", task_id)


def _report_artifact(run_dir: Path, name: str) -> Path | None:
    stem = str(name or "")
    for suffix in (REPORT_DOCUMENT_SUFFIX, REPORT_LEGACY_SUFFIX):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    if not stem:
        return None
    for suffix in (REPORT_DOCUMENT_SUFFIX, REPORT_LEGACY_SUFFIX):
        candidate = run_dir / f"{stem}{suffix}"
        if candidate.is_file():
            return candidate
    return None


def _report_locator(report_path) -> dict:
    from engines.backend_bridge.reports import REPORT_ROOT

    if not report_path:
        return {}
    path = Path(report_path)
    try:
        parts = path.relative_to(REPORT_ROOT).parts
    except ValueError:
        return {"report_path": path.as_posix()}
    run = parts[0] if parts else ""
    name = parts[-1] if parts else ""
    artifact = _report_artifact(REPORT_ROOT / run, name) if run and len(parts) > 1 else None
    target = artifact or path
    return {
        "report_run": run,
        "report_name": target.name,
        "report_path": target.as_posix(),
        "view_kind": (
            "document" if target.name.endswith(REPORT_DOCUMENT_SUFFIX) else "legacy_html"
        ),
    }


def _workflow_id(task: Task) -> int:
    import json

    try:
        payload = json.loads(task.result or "{}")
    except (TypeError, ValueError) as exc:
        raise ValueError("任务没有工作流编号") from exc
    if not isinstance(payload, dict) or not payload.get("workflow_id"):
        raise ValueError("任务没有工作流编号")
    return int(payload["workflow_id"])


def _binding(side: dict, *, include_admin_skills: bool = False):
    from engines.backend_bridge.workflow.bound_roles import RoleBinding

    credential_type = side.get("credential_type") or ""
    billing_provider = side.get("billing_provider") or ""
    if not billing_provider and credential_type:
        billing_provider = billing_provider_from_credential_type(credential_type)
    return RoleBinding(
        run_name=side["run_name"],
        system_prompt=side["system_prompt"],
        provider=side["provider"],
        credential_type=credential_type,
        api_key_env=side["api_key_env"],
        model_name=side["model_name"],
        base_url=side.get("base_url") or "",
        connection=dict(side.get("connection") or {}),
        model_class=side.get("model_class") or "",
        input_types=tuple(side.get("input_types") or ()),
        parameters=dict(side.get("parameters") or {}),
        model_config_id=side.get("model_config_id"),
        billing_provider=billing_provider,
        tools=tuple(side.get("tools") or []),
        skills=tuple(side.get("skills") or ()),
        include_admin_skills=include_admin_skills,
    )


def _include_admin_skills(task: Task) -> bool:
    from backend.shared.users import is_assistant_author

    return bool(is_assistant_author(task.created_by))


def _resolve_assistant_sop(task: Task) -> tuple[dict, str]:
    from backend.apps.ai_assistant import api as assistant_api

    if task.release_version:
        resolved = assistant_api.resolve_sop_release(_workflow_id(task), task.release_version)
    else:
        resolved = assistant_api.resolve_sop_workflow(_workflow_id(task))
    config = next(
        (row for row in api.list_task_attachments(task) if row.kind == "config"),
        None,
    )
    if config is None or not (config.body or "").strip():
        raise ValueError("任务没有里程碑 YAML")
    return resolved, config.body


async def _run_assistant_sop(
    task: Task,
    task_id: int,
    resolved: dict,
    yaml_text: str,
    failure: dict,
    include_admin_skills: bool = False,
):
    import tempfile

    from pathlib import Path

    from engines.ae_harness.workflow.sop import load_spec
    from engines.backend_bridge.workflow.bound_sop import run_bound_sop

    handle = tempfile.NamedTemporaryFile(suffix=".yaml", delete=False, mode="w", encoding="utf-8")
    handle.write(yaml_text)
    handle.close()
    path = Path(handle.name)
    try:
        spec = load_spec(path)
    finally:
        path.unlink(missing_ok=True)

    def _remember(report_path, _exc, usage):
        failure["report_path"] = report_path
        failure["usage"] = usage

    outcome = await run_bound_sop(
        spec,
        _binding(resolved["executor"], include_admin_skills=include_admin_skills),
        _binding(resolved["verifier"], include_admin_skills=include_admin_skills),
        serial=task.device_serial or "",
        task_id=task_id,
        report_title=task.title or "",
        on_abort=_remember,
    )
    used = {
        "executor_assistant_id": resolved["executor"]["assistant_id"],
        "verifier_assistant_id": resolved["verifier"]["assistant_id"],
        "executor_run_name": resolved["executor"]["run_name"],
        "verifier_run_name": resolved["verifier"]["run_name"],
    }
    return outcome, used


def _beat(task_id: int) -> None:
    close_old_connections()
    try:
        api.touch_heartbeat(task_id)
        still = Task.objects.filter(pk=task_id, status=TaskStatus.RUNNING).exists()
    except Exception:
        backend_log.exception("heartbeat failed id=%s", task_id)
        still = False
    finally:
        close_old_connections()
    if not still:
        _heartbeat_timers.pop(task_id, None)
        return
    timer = threading.Timer(HEARTBEAT_SECONDS, _beat, args=(task_id,))
    timer.daemon = True
    _heartbeat_timers[task_id] = timer
    timer.start()


def start_heartbeat(task_id: int) -> None:
    if task_id in _heartbeat_timers:
        return
    api.touch_heartbeat(task_id)
    timer = threading.Timer(HEARTBEAT_SECONDS, _beat, args=(task_id,))
    timer.daemon = True
    _heartbeat_timers[task_id] = timer
    timer.start()


def stop_heartbeat(task_id: int) -> None:
    timer = _heartbeat_timers.pop(task_id, None)
    if timer is not None:
        timer.cancel()


def schedule_cancel_release(
    task_id: int,
    serial: str,
    *,
    timeout: float = CANCEL_RELEASE_SECONDS,
) -> None:
    if not (serial or "").strip():
        return
    timer = threading.Timer(timeout, _force_release_device, args=(task_id, serial))
    timer.daemon = True
    _release_timers[task_id] = timer
    timer.start()


def release_device_now(task_id: int, serial: str) -> None:
    timer = _release_timers.pop(task_id, None)
    if timer is not None:
        timer.cancel()
    _workers.pop(task_id, None)
    api.release_device_reservation(task_id, serial)
    api.dispatch_pending_tasks()


def _force_release_device(task_id: int, serial: str) -> None:
    try:
        close_old_connections()
        thread = _workers.get(task_id)
        if thread is not None and thread.is_alive():
            _record_cancel_timeout(task_id)
        api.release_device_reservation(task_id, serial)
        api.dispatch_pending_tasks()
        _release_timers.pop(task_id, None)
    except Exception:  # noqa: BLE001 - 兜底放行失败只记日志，不能让计时器线程崩掉
        backend_log.exception("取消兜底放行失败 task_id=%s", task_id)
    finally:
        close_old_connections()


def _record_cancel_timeout(task_id: int) -> None:
    backend_log.warning(
        "取消超时：关闭后 %s 秒工作线程仍未退出，已强制放行设备 task_id=%s",
        CANCEL_RELEASE_SECONDS,
        task_id,
    )


def _finish_goal(task: Task, task_id: int) -> None:
    from backend.apps.ai_assistant import api as assistant_api
    from engines.backend_bridge.workflow.bound_goal import run_bound_goal

    resolved = assistant_api.resolve_sop_workflow(_workflow_id(task))
    include_admin_skills = _include_admin_skills(task)
    outcome = asyncio.run(
        run_bound_goal(
            task.goal or task.attachment or task.title,
            _binding(resolved["executor"], include_admin_skills=include_admin_skills),
            _binding(resolved["verifier"], include_admin_skills=include_admin_skills),
            task_id=task_id,
        )
    )
    api.claim_terminal(
        task_id,
        status=TaskStatus.COMPLETED if outcome.passed else TaskStatus.FAILED,
        result=api.dump_task_run_payload(
            {
                "status": "success" if outcome.passed else "fail",
                "verdict": outcome.verdict,
                "reason": outcome.message,
                **_report_locator(outcome.record.html_path if outcome.record else None),
            }
        ),
        release_device=False,
    )


def _finish_team(task: Task, task_id: int) -> None:
    from backend.apps.ai_assistant import api as assistant_api
    from engines.backend_bridge.workflow.bound_team import run_bound_team
    from engines.backend_bridge.workflow.team_breakdown import run_team_breakdown

    resolved = assistant_api.resolve_sop_workflow(_workflow_id(task))
    include_admin_skills = _include_admin_skills(task)
    members = [
        (
            _binding(item, include_admin_skills=include_admin_skills),
            str(item.get("description") or ""),
        )
        for item in resolved["members"]
    ]
    outcome = asyncio.run(
        run_bound_team(
            task.goal or task.attachment or task.title,
            _binding(resolved["leader"], include_admin_skills=include_admin_skills),
            members,
            task_id=task_id,
        )
    )
    result = run_team_breakdown(outcome.reply)
    result.update(_report_locator(outcome.record.html_path if outcome.record else None))
    api.claim_terminal(
        task_id,
        status=TaskStatus.COMPLETED if result.get("passed") else TaskStatus.FAILED,
        result=api.dump_task_run_payload(result),
        release_device=False,
    )


def run_task_async(task_id: int) -> None:
    from engines.backend_bridge.workflow.cancel import bind_cancel, clear_cancel

    close_old_connections()
    ephemeral = False
    yaml_path = ""
    serial = ""
    failure: dict = {}
    task = Task.objects.get(id=task_id)
    try:
        serial = task.device_serial or ""
        cancel_token = bind_cancel(task_id)
        del cancel_token
        start_heartbeat(task_id)

        if task.orchestration == "goal":
            _finish_goal(task, task_id)
            return
        if task.orchestration == "team":
            _finish_team(task, task_id)
            return
        if task.task_kind != "assistant_sop":
            raise RuntimeError("任务没有绑定工作流，旧的固定提示词入口已退役")
        if serial:
            warning = ensure_ready(serial)
            if warning:
                backend_log.warning("ADBKeyboard 预装失败 device=%s: %s", serial, warning)
        resolved, yaml_text = _resolve_assistant_sop(task)
        include_admin_skills = _include_admin_skills(task)
        outcome, used = asyncio.run(
            _run_assistant_sop(
                task,
                task_id,
                resolved,
                yaml_text,
                failure,
                include_admin_skills=include_admin_skills,
            )
        )
        passed = bool(outcome.steps) and all(item.passed for item in outcome.steps)
        failed_items = [item for item in outcome.steps if not item.passed]
        empty_steps = not outcome.steps
        if empty_steps:
            kind = "platform"
            reason = "没有步骤结论"
            terminal = TaskStatus.FAILED
            step_rows = [api.category_step(kind, reason)]
        elif passed:
            kind = ""
            reason = ""
            terminal = TaskStatus.COMPLETED
            step_rows = []
        else:
            kind = "verdict"
            reason = "；".join(f"{item.subject}：{item.message}" for item in failed_items)
            terminal = TaskStatus.FAILED
            step_rows = api.failed_step_rows(outcome.steps, kind)
        payload = {
            "status": "success" if terminal == TaskStatus.COMPLETED else "fail",
            "summary": reason,
            "reason": reason,
            "completed": [item.subject for item in outcome.steps if item.passed],
            "failed": [item.subject for item in failed_items],
            "cost_s": outcome.cost_s,
            **used,
            **_report_locator(outcome.report_path),
        }
        if step_rows:
            payload["failed_steps"] = step_rows
        if kind:
            payload["failure_kind"] = kind
        _record_task_usages(outcome.usages, task_id, outcome.model)
        costs, notes = api.summarize_ledger_cost(task_id)
        if notes:
            payload["unpriced"] = notes
        api.claim_terminal(
            task_id,
            status=terminal,
            result=api.dump_task_run_payload(payload),
            usage=_usage_totals(outcome.tokens),
            costs=costs,
            release_device=False,
        )
    except RunCancelled:
        payload = {
            "status": "cancelled",
            "reason": "用户关闭",
            **_report_locator(failure.get("report_path")),
        }
        usage = failure.get("usage") or {}
        _record_task_usages(usage.get("usages") or [], task_id, str(usage.get("model") or ""))
        costs, notes = api.summarize_ledger_cost(task_id)
        if notes:
            payload["unpriced"] = notes
        try:
            claimed = api.claim_terminal(
                task_id,
                status=TaskStatus.CANCELLED,
                result=api.dump_task_run_payload(payload),
                usage=_usage_totals(usage.get("tokens") or {}),
                costs=costs,
                release_device=False,
            )
            if claimed is None:
                api.attach_run_report(
                    task_id,
                    result=api.dump_task_run_payload(payload),
                    usage=_usage_totals(usage.get("tokens") or {}),
                    costs=costs,
                )
        except Exception:
            backend_log.exception("finalize cancelled task failed id=%s", task_id)
    except Exception as exc:
        backend_log.exception("async task failed id=%s", task_id)
        body = _failure_payload(
            exc,
            locals().get("step_rows") or None,
            failure.get("report_path"),
        )
        usage = failure.get("usage") or {}
        _record_task_usages(usage.get("usages") or [], task_id, str(usage.get("model") or ""))
        costs, notes = api.summarize_ledger_cost(task_id)
        if notes:
            body["unpriced"] = notes
        try:
            api.claim_terminal(
                task_id,
                status=_failure_status(exc),
                result=api.dump_task_run_payload(body),
                usage=_usage_totals(usage.get("tokens") or {}),
                costs=costs,
                release_device=False,
            )
        except Exception:
            backend_log.exception("finalize async task failed id=%s", task_id)
    finally:
        if ephemeral and yaml_path:
            Path(yaml_path).unlink(missing_ok=True)
        clear_cancel(task_id)
        stop_heartbeat(task_id)
        release_device_now(task_id, serial)
        close_old_connections()


def spawn_task_thread(task_id: int) -> None:
    thread = threading.Thread(
        target=run_task_async,
        args=(task_id,),
        daemon=True,
        name=f"ai-task-{task_id}",
    )
    _workers[task_id] = thread
    thread.start()
