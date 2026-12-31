from __future__ import annotations

import base64
import io

from django.db import transaction
from PIL import Image, UnidentifiedImageError

from backend.apps.ai_assistant.models import AIAssistant, AssistantModelConfig
from backend.apps.ai_assistant.services.assistant_id import generate_unique_assistant_id
from backend.apps.model_config import api as model_config_api

MARKERS = ("teal", "ink", "amber", "rose", "moss")
AVATAR_MAX_EDGE = 128
AVATAR_MAX_CHARS = 12 * 1024
AVATAR_MAX_PIXELS = 10_000_000


class AssistantRevisionConflict(Exception):
    pass


class AssistantRoleMissingError(Exception):
    pass


class AssistantIdExhaustedError(Exception):
    pass


class AvatarRejectedError(Exception):
    pass


def next_marker(latest: str | None) -> str:
    if latest not in MARKERS:
        return MARKERS[0]
    index = MARKERS.index(latest)
    return MARKERS[(index + 1) % len(MARKERS)]


def compress_avatar(raw: bytes) -> str:
    try:
        image = Image.open(io.BytesIO(raw))
        if image.width * image.height > AVATAR_MAX_PIXELS:
            raise AvatarRejectedError("头像像素过大")
        image = image.convert("RGB")
    except AvatarRejectedError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise AvatarRejectedError("头像无法识别") from exc
    image.thumbnail((AVATAR_MAX_EDGE, AVATAR_MAX_EDGE))
    encoded = ""
    for quality in (80, 60, 40, 25):
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=quality, optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        if len(encoded) <= AVATAR_MAX_CHARS:
            return encoded
    raise AvatarRejectedError("头像压缩后仍超过 12KB")


def prepare_create(
    display_name: str,
    credential_model_id: int | None,
    system_prompt: str,
    agent_kind: str,
    *,
    latest_marker: str | None,
    is_taken,
    avatar: bytes | None = None,
    tools: list | None = None,
    skills: list | None = None,
    model_parameters: dict | None = None,
    supports_text: bool = True,
    supports_image: bool = False,
) -> dict:
    if credential_model_id is None:
        raise AssistantRoleMissingError("请选择模型配置")
    try:
        model_config_api.resolve_agent_chat_runtime_spec(
            int(credential_model_id),
            model_parameters,
            supports_text=bool(supports_text),
            supports_image=bool(supports_image),
        )
    except LookupError as exc:
        raise AssistantRoleMissingError("模型配置不存在") from exc
    try:
        assistant_id = generate_unique_assistant_id(is_taken)
    except RuntimeError as exc:
        raise AssistantIdExhaustedError(str(exc)) from exc
    return {
        "assistant_id": assistant_id,
        "display_name": display_name,
        "avatar": compress_avatar(avatar) if avatar else "",
        "marker": next_marker(latest_marker),
        "system_prompt": system_prompt or "",
        "agent_kind": agent_kind or "",
        "tools": list(tools or []),
        "skills": list(skills or []),
    }


def update_assistant(assistant: AIAssistant, data: dict) -> AIAssistant:
    updates: dict = {}
    new_binding: tuple[int, dict, bool, bool] | None = None
    existing_binding = AssistantModelConfig.objects.filter(assistant_id=assistant.pk).first()
    model_keys_present = any(
        key in data
        for key in ("credential_model_id", "model_parameters", "supports_text", "supports_image")
    )
    if model_keys_present:
        if data.get("credential_model_id") is not None:
            model_id = int(data["credential_model_id"])
        elif existing_binding is not None:
            model_id = int(existing_binding.credential_model_id)
        else:
            raise AssistantRoleMissingError("请选择模型配置")
        model_changed = existing_binding is None or model_id != int(
            existing_binding.credential_model_id
        )
        if "model_parameters" in data:
            parameters = data.get("model_parameters") or {}
        elif model_changed or existing_binding is None:
            parameters = {}
        else:
            parameters = existing_binding.parameters or {}
        supports_text = (
            bool(data["supports_text"])
            if "supports_text" in data
            else (existing_binding.supports_text if existing_binding is not None else True)
        )
        supports_image = (
            bool(data["supports_image"])
            if "supports_image" in data
            else (existing_binding.supports_image if existing_binding is not None else False)
        )
        try:
            spec = model_config_api.resolve_agent_chat_runtime_spec(
                model_id,
                parameters,
                supports_text=supports_text,
                supports_image=supports_image,
            )
        except LookupError as exc:
            raise AssistantRoleMissingError("模型配置不存在") from exc
        new_binding = (
            model_id,
            spec["parameters"],
            supports_text,
            supports_image,
        )
    if "display_name" in data:
        updates["display_name"] = data["display_name"]
    if "system_prompt" in data:
        updates["system_prompt"] = data["system_prompt"]
    if "agent_kind" in data:
        updates["agent_kind"] = data["agent_kind"]
    if "tools" in data:
        updates["tools"] = list(data["tools"])
    if "skills" in data:
        updates["skills"] = list(data["skills"])
    if "avatar" in data:
        raw = data["avatar"]
        updates["avatar"] = "" if raw in (None, b"", "") else compress_avatar(raw)
    if "revision" in data and int(data["revision"]) != assistant.revision:
        raise AssistantRevisionConflict("内容已变化，请先刷新")
    runtime_changed = any(
        key in data
        for key in (
            "credential_model_id",
            "model_parameters",
            "supports_text",
            "supports_image",
            "system_prompt",
            "agent_kind",
            "tools",
            "skills",
        )
    )
    if runtime_changed and assistant.release_state == "published":
        updates["release_state"] = "draft"
    expected = int(assistant.revision)
    updates["revision"] = expected + 1
    with transaction.atomic():
        row = AIAssistant.objects.select_for_update().get(pk=assistant.pk)
        if int(row.revision) != expected:
            raise AssistantRevisionConflict("内容已变化，请先刷新")
        for key, value in updates.items():
            setattr(row, key, value)
        row.save()
        if new_binding is not None:
            AssistantModelConfig.objects.update_or_create(
                assistant=row,
                defaults={
                    "credential_model_id": new_binding[0],
                    "parameters": new_binding[1],
                    "supports_text": new_binding[2],
                    "supports_image": new_binding[3],
                },
            )
    assistant.refresh_from_db()
    return assistant


class AssistantInUseError(Exception):
    def __init__(self, names: list[str]):
        self.names = names
        quoted = "、".join(f"「{name}」" for name in names)
        super().__init__(f"该助手正被工作流{quoted}使用，请先解除绑定再删除")


def workflows_using(assistant_id: str) -> list[str]:
    from backend.apps.ai_assistant.models import AISopWorkflow

    names: list[str] = []
    for workflow in AISopWorkflow.objects.order_by("id"):
        bound = [
            workflow.executor_assistant_id,
            workflow.verifier_assistant_id,
            workflow.leader_assistant_id,
        ]
        bound.extend(str(item.get("assistant_id") or "") for item in workflow.members or [])
        if assistant_id in bound:
            names.append(workflow.name)
    return names


def delete_assistant(assistant: AIAssistant) -> None:
    names = workflows_using(assistant.assistant_id)
    if names:
        raise AssistantInUseError(names)
    assistant.delete()


def list_assistants():
    return AIAssistant.objects.defer("avatar").order_by("-created_at", "-id")


def get_assistant(assistant_id: str):
    return AIAssistant.objects.filter(assistant_id=assistant_id).first()
