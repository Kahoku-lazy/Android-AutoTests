from __future__ import annotations

from agentscope.credential import CredentialFactory
from django.db import transaction
from django.db.models import Prefetch
from django.db.models.deletion import ProtectedError
from django.utils import timezone

from utils.model_provider import billing_provider_from_credential_type

from ..models import AICredentialModel, AIModelCredential
from . import secrets
from .model_listing import (
    DEFAULT_PROTOCOL,
    list_available_models,
    normalize_base_url,
    validate_protocol,
)

__all__ = [
    "count_credential_models",
    "create_api_credential",
    "delete_credential_model",
    "discover_api_models",
    "get_credential_model",
    "list_agent_chat_options",
    "list_credential_models",
    "resolve_agent_chat_runtime_spec",
    "resolve_runtime_spec",
    "update_credential_model_classification",
]

_AGENT_CREDENTIAL_TYPES = {
    "openai_compatible": "openai_credential",
    "dashscope": "dashscope_credential",
    "deepseek": "deepseek_credential",
    "anthropic": "anthropic_credential",
    "gemini": "gemini_credential",
    "ollama": "ollama_credential",
}


def discover_api_models(api_protocol: str, base_url: str, api_key: str) -> list[dict]:
    return list_available_models(api_protocol, base_url, api_key)


def _clean_models(raw_models: list[dict]) -> list[dict]:
    cleaned: list[dict] = []
    seen: set[str] = set()
    for raw in raw_models:
        model_id = str(raw.get("model_id") or "").strip()
        if not model_id:
            raise ValueError("模型标识不能为空")
        if len(model_id) > 191:
            raise ValueError("模型标识不能超过 191 个字符")
        if model_id in seen:
            continue
        seen.add(model_id)
        metadata = raw.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}
        model_kind = str(raw.get("model_kind") or "").strip()
        model_class = str(raw.get("model_class") or "").strip()
        if len(model_kind) > 32:
            raise ValueError("模型族不能超过 32 个字符")
        if len(model_class) > 64:
            raise ValueError("模型实现标识不能超过 64 个字符")
        dimensions = raw.get("dimensions")
        if dimensions is not None and (
            isinstance(dimensions, bool) or not isinstance(dimensions, int) or dimensions <= 0
        ):
            raise ValueError("向量维度必须是正整数")
        cleaned.append(
            {
                "model_id": model_id,
                "display_name": str(raw.get("display_name") or "").strip()[:191],
                "owned_by": str(raw.get("owned_by") or "").strip()[:128],
                "model_kind": model_kind,
                "model_class": model_class,
                "dimensions": dimensions,
                "metadata": metadata,
            }
        )
    return cleaned


@transaction.atomic
def create_api_credential(data: dict) -> tuple[AIModelCredential, list[AICredentialModel]]:
    name = str(data.get("name") or "").strip()
    if not name:
        raise ValueError("请填写配置名称")
    if len(name) > 64:
        raise ValueError("配置名称不能超过 64 个字符")
    if AIModelCredential.objects.filter(name=name).exists():
        raise ValueError("配置名称已存在")
    protocol = validate_protocol(str(data.get("api_protocol") or DEFAULT_PROTOCOL))
    base_url = normalize_base_url(str(data.get("base_url") or ""))
    api_key = str(data.get("api_key") or "").strip()
    raw_models = data.get("models")
    models_provided = isinstance(raw_models, list)
    cleaned_models = _clean_models(raw_models or [])
    if not cleaned_models:
        raise ValueError("请先加载并保存至少一个模型")
    now = timezone.now()
    credential = AIModelCredential.objects.create(
        name=name,
        api_protocol=protocol,
        base_url=base_url,
        api_key_encrypted=secrets.encrypt_api_key(api_key) if api_key else "",
        api_key_hint=secrets.api_key_hint(api_key),
        last_fetched_at=now if models_provided else None,
        last_fetch_error="",
    )
    rows = [
        AICredentialModel(
            credential=credential,
            model_id=item["model_id"],
            display_name=item["display_name"],
            owned_by=item["owned_by"],
            model_kind=item["model_kind"],
            model_class=item["model_class"],
            dimensions=item["dimensions"],
            metadata=item["metadata"],
            fetched_at=now,
        )
        for item in cleaned_models
    ]
    if rows:
        AICredentialModel.objects.bulk_create(rows)
    return credential, rows


def count_credential_models() -> int:
    return AICredentialModel.objects.count()


def get_credential_model(model_pk: int) -> AICredentialModel:
    row = AICredentialModel.objects.select_related("credential").filter(pk=int(model_pk)).first()
    if row is None:
        raise LookupError("模型配置不存在")
    return row


def list_credential_models(model_kind: str = "") -> list[dict]:
    credentials = AIModelCredential.objects.prefetch_related(
        Prefetch("models", queryset=AICredentialModel.objects.order_by("model_id", "id"))
    ).order_by("id")
    rows: list[dict] = []
    for credential in credentials:
        models = list(credential.models.all())
        if model_kind:
            models = [model for model in models if model.model_kind == model_kind]
            if not models:
                continue
        credential_fields = {
            "credential_id": credential.id,
            "credential_name": credential.name,
            "api_protocol": credential.api_protocol,
            "base_url": credential.base_url,
            "api_key_hint": credential.api_key_hint,
        }
        if not models and not model_kind:
            rows.append(
                {
                    "row_key": f"{credential.id}:empty",
                    "id": None,
                    **credential_fields,
                    "model_id": "",
                    "display_name": "",
                    "owned_by": "",
                    "model_kind": "",
                    "model_class": "",
                    "dimensions": None,
                    "fetched_at": credential.last_fetched_at,
                    "updated_at": credential.updated_at,
                }
            )
            continue
        for model in models:
            rows.append(
                {
                    "row_key": f"{credential.id}:{model.id}",
                    "id": model.id,
                    **credential_fields,
                    "model_id": model.model_id,
                    "display_name": model.display_name,
                    "owned_by": model.owned_by,
                    "model_kind": model.model_kind,
                    "model_class": model.model_class,
                    "dimensions": model.dimensions,
                    "fetched_at": model.fetched_at,
                    "updated_at": model.updated_at,
                }
            )
    return rows


@transaction.atomic
def update_credential_model_classification(model_pk: int, data: dict) -> AICredentialModel:
    row = AICredentialModel.objects.select_for_update().filter(pk=int(model_pk)).first()
    if row is None:
        raise LookupError("模型记录不存在")
    update_fields: list[str] = []
    if "model_kind" in data:
        model_kind = str(data.get("model_kind") or "").strip()
        if len(model_kind) > 32:
            raise ValueError("模型族不能超过 32 个字符")
        row.model_kind = model_kind
        update_fields.append("model_kind")
    if "model_class" in data:
        model_class = str(data.get("model_class") or "").strip()
        if len(model_class) > 64:
            raise ValueError("模型实现标识不能超过 64 个字符")
        row.model_class = model_class
        update_fields.append("model_class")
    if "dimensions" in data:
        dimensions = data.get("dimensions")
        if dimensions is not None and (
            isinstance(dimensions, bool) or not isinstance(dimensions, int) or dimensions <= 0
        ):
            raise ValueError("向量维度必须是正整数")
        row.dimensions = dimensions
        update_fields.append("dimensions")
    if update_fields:
        update_fields.append("updated_at")
        row.save(update_fields=update_fields)
    return row


@transaction.atomic
def delete_credential_model(model_pk: int) -> dict:
    row = AICredentialModel.objects.select_for_update().filter(pk=int(model_pk)).first()
    if row is None:
        raise LookupError("模型记录不存在")
    credential_id = row.credential_id
    credential = AIModelCredential.objects.select_for_update().filter(pk=credential_id).first()
    try:
        row.delete()
    except ProtectedError as exc:
        raise ValueError("该模型仍被助手或知识库检索使用，不能删除") from exc
    credential_deleted = False
    if not AICredentialModel.objects.filter(credential_id=credential_id).exists():
        if credential is not None:
            credential.delete()
        credential_deleted = True
    return {
        "deleted_model_id": int(model_pk),
        "credential_id": credential_id,
        "credential_deleted": credential_deleted,
    }


def _agent_credential_type(api_protocol: str) -> str:
    protocol = str(api_protocol or "").strip()
    credential_type = _AGENT_CREDENTIAL_TYPES.get(protocol)
    if credential_type is None:
        raise ValueError(f"该 API 协议暂不支持 Agent 运行：{protocol or '未填写'}")
    return credential_type


def _credential_class(credential_type: str):
    credential_cls = CredentialFactory.get_credential_class(credential_type)
    if credential_cls is None:
        raise ValueError(f"不支持的 AgentScope 凭证类型：{credential_type}")
    return credential_cls


def _resolve_agent_chat_model_class(api_protocol: str, model_class: str):
    credential_type = _agent_credential_type(api_protocol)
    credential_cls = _credential_class(credential_type)
    getter = getattr(credential_cls, "get_chat_model_classes", None) or getattr(
        credential_cls, "get_chat_model_class", None
    )
    if getter is None:
        raise ValueError("该凭证不支持聊天模型")
    found = getter()
    classes = list(found) if isinstance(found, (list, tuple, set)) else [found]
    wanted = str(model_class or "").strip()
    if not wanted:
        raise ValueError("模型尚未填写模型实现标识")
    for candidate in classes:
        if getattr(candidate, "type", "") == wanted:
            return candidate
    raise ValueError(f"模型实现标识 {wanted!r} 不适用于当前凭证协议")


def _validate_embedding_support(api_protocol: str) -> str:
    credential_type = _agent_credential_type(api_protocol)
    credential_cls = _credential_class(credential_type)
    getter = getattr(credential_cls, "get_embedding_model_class", None)
    if getter is None:
        raise ValueError("该凭证不支持向量模型")
    try:
        found = getter()
    except Exception as exc:  # noqa: BLE001 - 凭证实现差异按不支持处理
        raise ValueError("该凭证不支持向量模型") from exc
    if not found:
        raise ValueError("该凭证不支持向量模型")
    return credential_type


def _validate_agent_chat_parameters(model_cls, parameters: dict | None) -> dict:
    if parameters is None:
        return {}
    if not isinstance(parameters, dict):
        raise ValueError("运行参数必须是 JSON 对象")
    params_cls = getattr(model_cls, "Parameters", None)
    if params_cls is None:
        if parameters:
            raise ValueError("该模型不支持运行参数")
        return {}
    fields = getattr(params_cls, "model_fields", {}) or {}
    unknown = sorted(str(key) for key in parameters if key not in fields)
    if unknown:
        raise ValueError(f"不支持的运行参数：{'、'.join(unknown)}")
    try:
        params_cls(**parameters)
    except Exception as exc:  # noqa: BLE001 - 把 Pydantic 校验错误转为可读消息
        raise ValueError(f"运行参数不合法：{exc}") from exc
    return dict(parameters)


def _assistant_input_types(supports_text: bool, supports_image: bool) -> list[str]:
    input_types: list[str] = []
    if supports_text:
        input_types.append("text/plain")
    if supports_image:
        input_types.append("image/*")
    if not input_types:
        raise ValueError("助手至少需要支持文本或图片之一")
    return input_types


def list_agent_chat_options() -> list[dict]:
    grouped: dict[int, dict] = {}
    rows = (
        AICredentialModel.objects.select_related("credential")
        .filter(model_kind="chat")
        .order_by("credential_id", "model_id", "id")
    )
    for row in rows:
        credential = row.credential
        try:
            _resolve_agent_chat_model_class(credential.api_protocol, row.model_class)
        except ValueError:
            continue
        entry = grouped.setdefault(
            credential.id,
            {
                "id": credential.id,
                "name": credential.name,
                "api_protocol": credential.api_protocol,
                "base_url": credential.base_url,
                "models": [],
            },
        )
        entry["models"].append(
            {
                "id": row.id,
                "model_id": row.model_id,
                "display_name": row.display_name,
                "model_kind": row.model_kind,
                "model_class": row.model_class,
            }
        )
    return sorted(grouped.values(), key=lambda item: item["id"])


def _base_runtime_spec(row: AICredentialModel) -> dict:
    credential = row.credential
    credential_type = _agent_credential_type(credential.api_protocol)
    connection = (
        {"host": credential.base_url}
        if credential_type == "ollama_credential"
        else {"base_url": credential.base_url}
    )
    return {
        "model_kind": row.model_kind,
        "provider": credential_type.removesuffix("_credential"),
        "credential_type": credential_type,
        "billing_provider": billing_provider_from_credential_type(credential_type),
        "api_key_env": f"AICREDENTIAL#{credential.id}",
        "connection": connection,
        "base_url": credential.base_url,
        "model_class": row.model_class,
        "formatter": "",
        "model_name": row.model_id,
        "voice": "",
        "dimensions": None,
        "credential_model_id": row.id,
        "model_config_id": row.id,
    }


def resolve_runtime_spec(
    credential_model_id: int,
    parameters: dict | None = None,
    *,
    supports_text: bool = True,
    supports_image: bool = False,
) -> dict:
    row = (
        AICredentialModel.objects.select_related("credential")
        .filter(pk=int(credential_model_id))
        .first()
    )
    if row is None:
        raise LookupError("模型配置不存在")
    credential = row.credential
    if row.model_kind == "embedding":
        _validate_embedding_support(credential.api_protocol)
        dimensions = row.dimensions
        if not isinstance(dimensions, int) or isinstance(dimensions, bool) or dimensions <= 0:
            raise ValueError("向量模型尚未配置有效的向量维度")
        spec = _base_runtime_spec(row)
        spec.update(
            {
                "model_kind": "embedding",
                "model_class": "",
                "input_types": [],
                "dimensions": dimensions,
                "parameters": {},
            }
        )
        return spec
    if row.model_kind != "chat":
        raise ValueError("当前仅支持聊天与向量模型")
    model_cls = _resolve_agent_chat_model_class(credential.api_protocol, row.model_class)
    validated = _validate_agent_chat_parameters(model_cls, parameters)
    spec = _base_runtime_spec(row)
    spec.update(
        {
            "model_kind": "chat",
            "input_types": _assistant_input_types(
                bool(supports_text),
                bool(supports_image),
            ),
            "parameters": validated,
        }
    )
    return spec


def resolve_agent_chat_runtime_spec(
    credential_model_id: int,
    parameters: dict | None = None,
    *,
    supports_text: bool = True,
    supports_image: bool = False,
) -> dict:
    spec = resolve_runtime_spec(
        credential_model_id,
        parameters,
        supports_text=supports_text,
        supports_image=supports_image,
    )
    if spec.get("model_kind") != "chat":
        raise ValueError("助手只能选择聊天模型")
    return spec
