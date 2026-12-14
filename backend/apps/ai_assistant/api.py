from __future__ import annotations

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from backend.apps.ai_assistant.models import (
    AIAssistant,
    AIAssistantMessage,
    AIAssistantThread,
    AISopWorkflow,
    AssistantAuthorGrant,
    AssistantRelease,
    ModelUseGrant,
)
from backend.apps.ai_assistant.services.assistant_attachments import (
    THUMB_SALT,
    THUMB_TTL_S,
    AttachmentRejectedError,
    attachment_row,
    find_thread_attachment,
)
from backend.apps.ai_assistant.services.assistant_attachments import (
    delete_pending_attachment as delete_thread_attachment,
)
from backend.apps.ai_assistant.services.assistant_attachments import (
    save_attachment as save_thread_attachment,
)
from backend.apps.ai_assistant.services.assistant_cards import (
    AssistantIdExhaustedError,
    AssistantInUseError,
    AssistantRevisionConflict,
    AssistantRoleMissingError,
    AvatarRejectedError,
    delete_assistant,
    get_assistant,
    list_assistants,
    prepare_create,
    update_assistant,
)
from backend.apps.ai_assistant.services.assistant_threads import (
    ThreadBusyError,
    cancel_thread,
    delete_thread,
    finish_message,
    get_thread,
    interrupt_if_stale,
    is_safe_report_id,
    list_messages,
    list_sessions,
    list_thread_logs,
    message_page,
    message_rows,
    new_thread_fields,
    read_thread_stream,
    rename_thread,
    resolve_thread_report,
    send_message,
    sweep_stale_running,
)
from backend.apps.ai_assistant.services.log_ticket import (
    LogTicketError,
    consume_log_ticket,
    issue_log_ticket,
)
from backend.apps.ai_assistant.services.sop_workflows import (
    KIND_CASE,
    KIND_REQUIREMENT,
    KIND_UI,
    ORCHESTRATION_GOAL,
    ORCHESTRATION_SOP,
    ORCHESTRATION_TEAM,
    WorkflowAssistantMissingError,
    WorkflowBindingError,
    WorkflowNameError,
    WorkflowPairError,
    WorkflowRoleMissingError,
    _side_label,
    get_workflow,
    list_workflows,
    prepare_workflow,
    resolve_workflow,
)
from backend.apps.model_config import api as model_config_api
from backend.shared.users import is_operator, is_superuser

__all__ = [
    "AISopWorkflow",
    "AttachmentRejectedError",
    "AssistantIdExhaustedError",
    "AssistantInUseError",
    "AssistantRevisionConflict",
    "publish_assistant",
    "publish_workflow",
    "AssistantRoleMissingError",
    "ThreadBusyError",
    "AvatarRejectedError",
    "KIND_CASE",
    "KIND_REQUIREMENT",
    "KIND_UI",
    "ORCHESTRATION_GOAL",
    "ORCHESTRATION_SOP",
    "ORCHESTRATION_TEAM",
    "WorkflowAssistantMissingError",
    "WorkflowBindingError",
    "WorkflowNameError",
    "WorkflowPairError",
    "WorkflowRoleMissingError",
    "cancel_thread",
    "interrupt_if_stale",
    "attachment_row",
    "find_thread_attachment",
    "create_assistant",
    "can_select_model",
    "grant_assistant_author",
    "grant_model_use",
    "list_selectable_model_configs",
    "revoke_model_use",
    "has_assistant_author_grant",
    "revoke_assistant_author",
    "create_thread",
    "finish_message",
    "create_sop_workflow",
    "delete_assistant",
    "delete_sop_workflow",
    "delete_thread",
    "delete_thread_attachment",
    "save_thread_attachment",
    "get_assistant",
    "get_thread",
    "is_safe_report_id",
    "issue_log_ticket",
    "consume_log_ticket",
    "LogTicketError",
    "THUMB_SALT",
    "THUMB_TTL_S",
    "get_sop_workflow",
    "list_assistants",
    "list_messages",
    "list_thread_logs",
    "list_sessions",
    "message_page",
    "message_rows",
    "read_thread_stream",
    "resolve_thread_report",
    "list_sop_workflows",
    "rename_thread",
    "resolve_sop_release",
    "resolve_sop_workflow",
    "send_message",
    "update_assistant",
    "update_sop_workflow",
    "detach_reports",
    "locate_report_messages",
]


def grant_assistant_author(user_id: int) -> AssistantAuthorGrant:
    if int(user_id) <= 0:
        raise ValueError("账号不存在")
    grant, _ = AssistantAuthorGrant.objects.get_or_create(user_id=int(user_id))
    return grant


def sweep_stale_threads(now=None) -> int:
    return sweep_stale_running(now)


def revoke_assistant_author(user_id: int) -> bool:
    deleted, _ = AssistantAuthorGrant.objects.filter(user_id=int(user_id)).delete()
    return deleted > 0


def has_assistant_author_grant(user_id: int) -> bool:
    return AssistantAuthorGrant.objects.filter(user_id=int(user_id)).exists()


def create_assistant(
    display_name: str,
    model_config_id: int | None,
    system_prompt: str = "",
    agent_kind: str = "",
    *,
    avatar: bytes | None = None,
    tools: list | None = None,
    skills: list | None = None,
):
    latest = (
        AIAssistant.objects.order_by("-created_at", "-id").values_list("marker", flat=True).first()
    )
    attempts = 4
    last_error: IntegrityError | None = None
    for _attempt in range(attempts):
        fields = prepare_create(
            display_name,
            model_config_id,
            system_prompt,
            agent_kind,
            latest_marker=latest,
            is_taken=lambda candidate: AIAssistant.objects.filter(assistant_id=candidate).exists(),
            avatar=avatar,
            tools=tools,
            skills=skills,
        )
        try:
            with transaction.atomic():
                return AIAssistant.objects.create(**fields)
        except IntegrityError as exc:
            if not AIAssistant.objects.filter(assistant_id=fields["assistant_id"]).exists():
                raise
            last_error = exc
    raise AssistantIdExhaustedError("助手编号冲突") from last_error


def grant_model_use(user_id: int, model_config_id: int) -> ModelUseGrant:
    config = model_config_api.get_model_config(model_config_id)
    grant, _ = ModelUseGrant.objects.get_or_create(user_id=int(user_id), model_config_id=config.id)
    return grant


def revoke_model_use(user_id: int, model_config_id: int) -> bool:
    deleted, _ = ModelUseGrant.objects.filter(
        user_id=int(user_id),
        model_config_id=int(model_config_id),
    ).delete()
    return deleted > 0


def can_select_model(user_id: int, model_config_id: int) -> bool:
    if not user_id:
        return False
    if is_operator(user_id) or is_superuser(user_id):
        return True
    return ModelUseGrant.objects.filter(
        user_id=int(user_id),
        model_config_id=int(model_config_id),
    ).exists()


def list_selectable_model_configs(user_id: int):
    if not user_id:
        return []
    configs = model_config_api.list_model_configs("chat")
    if is_operator(user_id) or is_superuser(user_id):
        return configs
    granted = set(
        ModelUseGrant.objects.filter(user_id=int(user_id)).values_list("model_config_id", flat=True)
    )
    return [config for config in configs if config.id in granted]


def create_sop_workflow(
    name: str,
    executor_assistant_id: str = "",
    verifier_assistant_id: str = "",
    *,
    orchestration: str = ORCHESTRATION_SOP,
    kind: str = KIND_UI,
    leader_assistant_id: str = "",
    members: list[dict] | None = None,
) -> AISopWorkflow:
    workflow = AISopWorkflow.objects.create(
        **prepare_workflow(
            name,
            orchestration,
            kind,
            executor_assistant_id,
            verifier_assistant_id,
            leader_assistant_id,
            members,
        )
    )
    return workflow


def update_sop_workflow(
    workflow: AISopWorkflow,
    name: str,
    executor_assistant_id: str = "",
    verifier_assistant_id: str = "",
    *,
    leader_assistant_id: str = "",
    members: list[dict] | None = None,
    revision: int | None = None,
) -> AISopWorkflow:
    fields = prepare_workflow(
        name,
        workflow.orchestration,
        workflow.kind,
        executor_assistant_id,
        verifier_assistant_id,
        leader_assistant_id,
        members,
    )
    expected = int(workflow.revision)
    if revision is not None and int(revision) != expected:
        raise ValueError("内容已变化，请先刷新")
    changed = any(getattr(workflow, key) != value for key, value in fields.items())
    fields["revision"] = expected + 1
    fields["updated_at"] = timezone.now()
    if changed and workflow.release_state == "published":
        fields["release_state"] = "draft"
    updated = AISopWorkflow.objects.filter(pk=workflow.pk, revision=expected).update(**fields)
    if not updated:
        raise ValueError("内容已变化，请先刷新")
    workflow.refresh_from_db()
    return workflow


def delete_sop_workflow(workflow: AISopWorkflow) -> None:
    workflow.delete()


def list_sop_workflows() -> list[AISopWorkflow]:
    return list_workflows()


def get_sop_workflow(workflow_id: int) -> AISopWorkflow:
    return get_workflow(workflow_id)


def resolve_sop_workflow(workflow_id: int) -> dict:
    workflow = get_workflow(workflow_id)
    release = (
        AssistantRelease.objects.filter(target_kind="workflow", target_id=str(workflow_id))
        .order_by("-version")
        .first()
    )
    if release is None:
        return resolve_workflow(workflow)
    resolved = _resolved_from_release(release)
    if not _release_covers(workflow, resolved):
        return resolve_workflow(workflow)
    return _merge_live_models(resolved)


def resolve_sop_release(workflow_id: int, version: int) -> dict:
    release = AssistantRelease.objects.filter(
        target_kind="workflow",
        target_id=str(workflow_id),
        version=int(version),
    ).first()
    if release is None:
        raise LookupError("任务记录的发布版本不存在")
    return _merge_live_models(_resolved_from_release(release))


def _merge_live_models(resolved: dict) -> dict:
    if "members" in resolved:
        sides = [("leader", resolved.get("leader"))]
        sides.extend(
            (f"member:{index}", item)
            for index, item in enumerate(resolved.get("members") or [], start=1)
        )
    else:
        sides = [("executor", resolved.get("executor")), ("verifier", resolved.get("verifier"))]
    for side_key, side in sides:
        if not isinstance(side, dict):
            continue
        assistant_id = str(side.get("assistant_id") or "")
        card = AIAssistant.objects.filter(assistant_id=assistant_id).first()
        if card is None:
            raise WorkflowBindingError(f"{_side_label(side_key)}名片不存在")
        side.update(_live_model_fields(card, _side_label(side_key)))
    return resolved


def _live_model_fields(card: AIAssistant, label: str) -> dict:
    if not card.model_config_id:
        raise WorkflowRoleMissingError(label)
    try:
        config = model_config_api.get_model_config(card.model_config_id)
    except LookupError as exc:
        raise WorkflowRoleMissingError(label) from exc
    if not config.enabled:
        raise WorkflowBindingError(f"{label}的模型配置已停用")
    if config.model_kind != "chat":
        raise WorkflowBindingError(f"{label}只能绑定聊天模型")
    return {
        "provider": config.provider,
        "api_key_env": config.api_key_env,
        "model_name": config.model_name,
        "base_url": config.base_url,
        "input_types": list(config.input_types or []),
        "parameters": dict(config.parameters or {}),
        "model_config_id": config.id,
    }


def _resolved_from_release(release: AssistantRelease) -> dict:
    payload = release.payload
    if str(payload.get("orchestration") or "") == ORCHESTRATION_TEAM:
        leader = dict(payload.get("leader") or {})
        members = [dict(item) for item in payload.get("members") or [] if isinstance(item, dict)]
        _refresh_team_run_names(leader, members)
        return {"leader": leader, "members": members, "version": release.version}
    executor = dict(payload.get("executor") or {})
    verifier = dict(payload.get("verifier") or {})
    _refresh_run_names(executor, verifier)
    return {"executor": executor, "verifier": verifier, "version": release.version}


def _release_covers(workflow: AISopWorkflow, resolved: dict) -> bool:
    if workflow.orchestration == ORCHESTRATION_TEAM:
        leader = resolved.get("leader") or {}
        members = [item for item in resolved.get("members") or [] if isinstance(item, dict)]
        if not leader.get("assistant_id") or not members:
            return False
        return all(item.get("assistant_id") for item in members)
    executor = resolved.get("executor") or {}
    verifier = resolved.get("verifier") or {}
    return bool(executor.get("assistant_id")) and bool(verifier.get("assistant_id"))


def _refresh_run_names(executor: dict, verifier: dict) -> None:
    from backend.apps.ai_assistant.services.sop_workflows import align_run_names

    ids = [str(side.get("assistant_id") or "") for side in (executor, verifier)]
    names = dict(
        AIAssistant.objects.filter(assistant_id__in=[item for item in ids if item]).values_list(
            "assistant_id", "display_name"
        )
    )
    for side in (executor, verifier):
        assistant_id = str(side.get("assistant_id") or "")
        current = names.get(assistant_id)
        if assistant_id and current:
            side["run_name"] = current
    align_run_names(executor, verifier)


def _refresh_team_run_names(leader: dict, members: list[dict]) -> None:
    sides = [leader, *members]
    ids = [str(side.get("assistant_id") or "") for side in sides]
    names = dict(
        AIAssistant.objects.filter(assistant_id__in=[item for item in ids if item]).values_list(
            "assistant_id", "display_name"
        )
    )
    for side in sides:
        assistant_id = str(side.get("assistant_id") or "")
        current = names.get(assistant_id)
        if assistant_id and current:
            side["run_name"] = current


def _release_payload_for_assistant(card: AIAssistant) -> dict:
    return {
        "assistant_id": card.assistant_id,
        "run_name": card.display_name,
        "system_prompt": card.system_prompt,
        "agent_kind": card.agent_kind,
        "tools": list(card.tools or []),
        "skills": list(card.skills or []),
    }


def _next_release(kind: str, target_id: str, payload: dict) -> AssistantRelease:
    latest = (
        AssistantRelease.objects.filter(target_kind=kind, target_id=target_id)
        .order_by("-version")
        .values_list("version", flat=True)
        .first()
    )
    return AssistantRelease.objects.create(
        target_kind=kind,
        target_id=target_id,
        version=int(latest or 0) + 1,
        payload=payload,
    )


def publish_assistant(card: AIAssistant) -> AssistantRelease:
    if not card.model_config_id:
        raise ValueError("请先选择模型配置")
    try:
        config = model_config_api.get_model_config(card.model_config_id)
    except LookupError as exc:
        raise ValueError("模型配置不存在，无法发布") from exc
    if config.model_kind != "chat":
        raise ValueError("助手只能绑定聊天模型")
    with transaction.atomic():
        locked = AIAssistant.objects.select_for_update().get(pk=card.pk)
        if locked.release_state == "published":
            raise ValueError("已经发布，请先改一版再发")
        release = _next_release(
            AssistantRelease.KIND_ASSISTANT,
            locked.assistant_id,
            _release_payload_for_assistant(locked),
        )
        locked.release_state = "published"
        locked.revision += 1
        locked.save(update_fields=["release_state", "revision", "updated_at"])
    card.release_state = "published"
    card.revision = locked.revision
    return release


def _published_card(assistant_id: str, message: str) -> AIAssistant:
    card = AIAssistant.objects.filter(assistant_id=assistant_id, release_state="published").first()
    if card is None:
        raise WorkflowBindingError(message)
    if not card.model_config_id:
        raise WorkflowBindingError(f"助手「{card.display_name}」没有模型配置")
    try:
        model_config_api.get_model_config(card.model_config_id)
    except LookupError as exc:
        raise WorkflowBindingError(f"助手「{card.display_name}」引用的模型配置不存在") from exc
    return card


def _pair_release_payload(workflow: AISopWorkflow) -> dict:
    from backend.apps.ai_assistant.services.sop_workflows import align_run_names

    executor = _published_card(workflow.executor_assistant_id, "两侧名片都要先发布")
    verifier = _published_card(workflow.verifier_assistant_id, "两侧名片都要先发布")
    payload = {
        "name": workflow.name,
        "orchestration": workflow.orchestration,
        "kind": workflow.kind,
        "executor_assistant_id": workflow.executor_assistant_id,
        "verifier_assistant_id": workflow.verifier_assistant_id,
        "executor": _release_payload_for_assistant(executor),
        "verifier": _release_payload_for_assistant(verifier),
    }
    align_run_names(payload["executor"], payload["verifier"])
    return payload


def _team_release_payload(workflow: AISopWorkflow) -> dict:
    leader = _published_card(workflow.leader_assistant_id, "队长与成员名片都要先发布")
    members = []
    for item in workflow.members or []:
        card = _published_card(str(item.get("assistant_id") or ""), "队长与成员名片都要先发布")
        members.append(
            {
                **_release_payload_for_assistant(card),
                "description": str(item.get("description") or ""),
            }
        )
    return {
        "name": workflow.name,
        "orchestration": workflow.orchestration,
        "kind": workflow.kind,
        "leader_assistant_id": workflow.leader_assistant_id,
        "leader": _release_payload_for_assistant(leader),
        "members": members,
    }


def publish_workflow(workflow: AISopWorkflow) -> AssistantRelease:
    with transaction.atomic():
        locked = AISopWorkflow.objects.select_for_update().get(pk=workflow.pk)
        if locked.release_state == "published":
            raise ValueError("已经发布，请先改一版再发")
        if locked.orchestration == ORCHESTRATION_TEAM:
            payload = _team_release_payload(locked)
        else:
            payload = _pair_release_payload(locked)
        release = _next_release(AssistantRelease.KIND_WORKFLOW, str(locked.id), payload)
        locked.release_state = "published"
        locked.revision += 1
        locked.save(update_fields=["release_state", "revision", "updated_at"])
    workflow.release_state = "published"
    workflow.revision = locked.revision
    return release


def create_thread(assistant_id: str = "", user_id: str = ""):
    if assistant_id and not AIAssistant.objects.filter(assistant_id=assistant_id).exists():
        raise AIAssistant.DoesNotExist(assistant_id)
    return AIAssistantThread.objects.create(**new_thread_fields(assistant_id, user_id=user_id))


def detach_reports(pairs: list[tuple[str, str]] | None = None) -> int:
    rows = AIAssistantMessage.objects.exclude(report_id="")
    if pairs is not None:
        query = Q()
        for thread_id, report_id in pairs:
            query |= Q(thread__thread_id=str(thread_id), report_id=str(report_id))
        if not query:
            return 0
        rows = rows.filter(query)
    return rows.update(report_id="")


def report_locator_triples() -> list[tuple[str, str, str]]:
    rows = (
        AIAssistantMessage.objects.exclude(report_id="")
        .values_list("thread__assistant_id", "thread__thread_id", "report_id")
        .distinct()
    )
    return [
        (str(assistant_id or ""), str(thread_id or ""), str(report_id or ""))
        for assistant_id, thread_id, report_id in rows
        if assistant_id and thread_id and report_id
    ]


def locate_report_messages(
    pairs: list[tuple[str, str]],
) -> dict[tuple[str, str], list[tuple[str, str, str]]]:
    wanted = {
        (str(thread_id), str(report_id))
        for thread_id, report_id in pairs
        if str(thread_id or "") and str(report_id or "")
    }
    found: dict[tuple[str, str], list[tuple[str, str, str]]] = {}
    if not wanted:
        return found
    query = Q()
    for thread_id, report_id in wanted:
        query |= Q(thread__thread_id=thread_id, report_id=report_id)
    rows = (
        AIAssistantMessage.objects.filter(query)
        .exclude(report_id="")
        .values_list("thread__thread_id", "report_id", "thread__assistant_id")
        .distinct()
    )
    for thread_id, report_id, assistant_id in rows:
        key = (str(thread_id), str(report_id))
        entry = (str(assistant_id or ""), key[0], key[1])
        bucket = found.setdefault(key, [])
        if entry not in bucket:
            bucket.append(entry)
    return found
