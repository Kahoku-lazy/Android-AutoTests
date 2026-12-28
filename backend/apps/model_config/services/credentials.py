from __future__ import annotations

from typing import Any

from agentscope.credential import CredentialFactory

from utils.model_provider import (
    billing_provider_from_credential_type,
    provider_from_credential_type,
)

__all__ = [
    "api_key_required",
    "billing_provider_from_credential_type",
    "credential_address_field",
    "credential_kinds",
    "credential_options",
    "default_model_class",
    "model_classes",
    "normalize_provider_id",
    "provider_from_credential_type",
    "SUPPORTED_MODEL_KINDS",
    "validate_source",
]

SUPPORTED_MODEL_KINDS = ("chat", "embedding")
_KINDS = SUPPORTED_MODEL_KINDS
QUICK_MODEL_KINDS = SUPPORTED_MODEL_KINDS
QUICK_CREDENTIAL_TYPES = {
    kind: {
        "chat": ("deepseek_credential", "dashscope_credential", "openai_credential"),
        "embedding": ("dashscope_credential", "openai_credential"),
    }[kind]
    for kind in SUPPORTED_MODEL_KINDS
}
_KIND_GETTER = {
    "chat": "get_chat_model_classes",
    "embedding": "get_embedding_model_class",
}
_META_FIELDS = {"id", "name", "type", "api_key"}
_SKIPPED_CREDENTIALS = {"typesafe_credential"}


def normalize_provider_id(value: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if len(text) > 32:
        raise ValueError("厂商（Provider ID）不能超过 32 个字符")
    if any(char.isspace() for char in text) or "#" in text:
        raise ValueError("厂商（Provider ID）不能包含空白或 #")
    return text


def api_key_required(credential_type: str) -> bool:
    credential_cls = _credential_class(credential_type)
    return "api_key" in (getattr(credential_cls, "model_fields", {}) or {})


def credential_address_field(credential_type: str) -> str:
    credential_cls = _credential_class(credential_type)
    fields = getattr(credential_cls, "model_fields", {}) or {}
    for name in ("base_url", "api_host", "host"):
        if name in fields:
            return name
    return ""


def _schema_type(schema: dict) -> str:
    prop = (schema.get("properties") or {}).get("type") or {}
    return str(prop.get("const") or prop.get("default") or "")


def _field_type(prop: dict) -> str:
    if prop.get("type"):
        return str(prop["type"])
    for item in prop.get("anyOf") or []:
        value = item.get("type")
        if value and value != "null":
            return str(value)
    if prop.get("enum"):
        return "string"
    return "string"


def _credential_schemas() -> list[dict]:
    return list(CredentialFactory.list_schemas() or [])


def _credential_schema(credential_type: str) -> dict | None:
    wanted = str(credential_type or "").strip()
    for schema in _credential_schemas():
        if _schema_type(schema) == wanted:
            return schema
    return None


def _credential_class(credential_type: str):
    wanted = str(credential_type or "").strip()
    if not wanted or wanted in _SKIPPED_CREDENTIALS:
        raise ValueError("不支持的凭证类型")
    try:
        found = CredentialFactory.get_credential_class(wanted)
    except Exception as exc:
        raise ValueError(f"凭证类型无效：{wanted}") from exc
    if found is None:
        raise ValueError("不支持的凭证类型")
    return found


def credential_options() -> list[dict]:
    result = []
    for schema in _credential_schemas():
        credential_type = _schema_type(schema)
        if not credential_type or credential_type in _SKIPPED_CREDENTIALS:
            continue
        properties = dict(schema.get("properties") or {})
        required = set(schema.get("required") or [])
        fields = []
        for name, prop in properties.items():
            if name in _META_FIELDS:
                continue
            fields.append(
                {
                    "name": name,
                    "label": str(prop.get("title") or name),
                    "type": _field_type(prop),
                    "default": prop.get("default"),
                    "description": str(prop.get("description") or ""),
                    "required": name in required,
                }
            )
        result.append(
            {
                "type": credential_type,
                "label": str(schema.get("title") or credential_type),
                "description": str(schema.get("description") or ""),
                "api_key_required": "api_key" in properties,
                "kinds": credential_kinds(credential_type),
                "fields": fields,
            }
        )
    return result


def credential_kinds(credential_type: str) -> list[str]:
    credential_cls = _credential_class(credential_type)
    result = []
    for kind in _KINDS:
        getter = getattr(credential_cls, _KIND_GETTER[kind], None)
        if getter is None:
            continue
        try:
            found = getter()
        except Exception:
            found = None
        if isinstance(found, (list, tuple, set)):
            supported = len(found) > 0
        else:
            supported = found is not None
        if supported:
            result.append(kind)
    return result


def validate_source(credential_type: str, api_key_env: str, connection: dict | None) -> dict:
    credential_cls = _credential_class(credential_type)
    if connection is None:
        connection = {}
    if not isinstance(connection, dict):
        raise ValueError("凭证连接配置必须是对象")
    allowed = set(getattr(credential_cls, "model_fields", {}) or {}) - _META_FIELDS
    unknown = sorted(key for key in connection if key not in allowed)
    if unknown:
        raise ValueError(f"该凭证不支持字段：{'、'.join(unknown)}")
    cleaned = {key: value for key, value in connection.items() if value not in (None, "")}
    needs_key = "api_key" in (getattr(credential_cls, "model_fields", {}) or {})
    if needs_key and not str(api_key_env or "").strip():
        raise ValueError("该凭证必须填写密钥环境变量名")
    payload: dict[str, Any] = {"type": credential_type, **cleaned}
    if needs_key:
        payload["api_key"] = "validation"
    try:
        CredentialFactory.from_dict(payload)
    except Exception as exc:  # noqa: BLE001 - 凭证库校验错误统一转可读消息
        raise ValueError(f"凭证连接参数不合法：{exc}") from exc
    return cleaned


def model_classes(credential_type: str, model_kind: str) -> list:
    credential_cls = _credential_class(credential_type)
    kind = str(model_kind or "chat")
    getter_name = _KIND_GETTER.get(kind)
    if getter_name is None:
        raise ValueError(f"不支持的模型类型 {model_kind!r}")
    getter = getattr(credential_cls, getter_name, None)
    if getter is None:
        raise ValueError(f"该凭证不支持 {kind} 模型")
    try:
        found = getter()
    except Exception as exc:  # noqa: BLE001 - 凭证实现差异按不支持处理
        raise ValueError(str(exc)) from exc
    if found is None:
        return []
    if isinstance(found, (list, tuple, set)):
        return list(found)
    return [found]


def default_model_class(credential_type: str, model_kind: str) -> str:
    classes = model_classes(credential_type, model_kind)
    if not classes:
        raise ValueError(f"该凭证没有可用的 {model_kind} 实现")
    return str(getattr(classes[0], "type", "") or "")
