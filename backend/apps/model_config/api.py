from __future__ import annotations

import uuid

from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlsplit

from django.db.models.deletion import ProtectedError

from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.model_config.services import catalog, credentials
from backend.apps.model_config.services.discover import discover_models_for_kind
from backend.apps.model_config.services.secrets import (
    api_key_hint,
    encrypt_api_key,
    resolve_configured_api_key,
)
from utils.model_provider import DEFAULT_FORMATTER_BY_MODEL_CLASS, FORMATTER_CHOICES

__all__ = [
    "ModelConfigDTO",
    "ModelSourceDTO",
    "billing_provider_from_credential_type",
    "count_model_configs",
    "delete_model_config",
    "discover_models_for_kind",
    "find_by_api_key_env",
    "get_model_config",
    "list_model_configs",
    "quick_create_model_configs",
    "quick_update_model_config",
    "resolve_configured_api_key",
]

billing_provider_from_credential_type = credentials.billing_provider_from_credential_type


@dataclass(frozen=True)
class ModelConfigDTO:
    id: int
    provider: str
    source: str
    credential_type: str
    connection: dict
    billing_provider: str
    api_key_env: str
    model_class: str
    formatter: str
    model_kind: str
    input_types: list | None
    context_size: int | None
    enabled: bool
    voice: str
    dimensions: int | None
    base_url: str
    model_name: str
    updated_at: datetime

    def runtime_spec(self) -> dict:
        return {
            "model_kind": self.model_kind,
            "provider": self.provider,
            "credential_type": self.credential_type,
            "billing_provider": self.billing_provider,
            "api_key_env": self.api_key_env,
            "connection": dict(self.connection or {}),
            "base_url": self.base_url,
            "model_class": self.model_class,
            "formatter": self.formatter,
            "model_name": self.model_name,
            "input_types": list(self.input_types or []),
            "context_size": self.context_size,
            "voice": self.voice,
            "dimensions": self.dimensions,
            "model_config_id": self.id,
        }


@dataclass(frozen=True)
class ModelSourceDTO:
    id: int
    name: str
    credential_type: str
    api_key_env: str
    connection: dict
    kinds: list
    sort_order: int


def _source_base_url(source) -> str:
    connection = dict(source.connection or {})
    return str(connection.get("base_url") or connection.get("host") or "")


def _source_dto(source: AIModelSource) -> ModelSourceDTO:
    return ModelSourceDTO(
        id=source.id,
        name=source.name,
        credential_type=source.credential_type,
        api_key_env=source.api_key_env,
        connection=dict(source.connection or {}),
        kinds=list(source.kinds or []),
        sort_order=source.sort_order,
    )


def _to_dto(config: AIModelConfig) -> ModelConfigDTO:
    source = config.source
    connection = dict(source.connection or {})
    return ModelConfigDTO(
        id=config.id,
        provider=config.provider,
        source=source.name,
        credential_type=source.credential_type,
        connection=connection,
        billing_provider=credentials.billing_provider_from_credential_type(source.credential_type),
        api_key_env=source.api_key_env,
        model_class=config.model_class,
        formatter=config.formatter,
        model_kind=config.model_kind,
        input_types=config.input_types,
        context_size=config.context_size,
        enabled=config.enabled,
        voice=config.voice,
        dimensions=config.dimensions,
        base_url=_source_base_url(source),
        model_name=config.model_name,
        updated_at=config.updated_at,
    )


def get_model_config(config_id: int) -> ModelConfigDTO:
    config = catalog.get_model_config(config_id)
    return _to_dto(config)


def list_model_configs(model_kind: str = "") -> list[ModelConfigDTO]:
    return [_to_dto(config) for config in catalog.list_model_configs(model_kind)]


def count_model_configs() -> int:
    return AIModelConfig.objects.count()


def find_by_api_key_env(api_key_env: str) -> ModelConfigDTO | None:
    config = catalog.find_by_api_key_env(api_key_env)
    return _to_dto(config) if config is not None else None


def delete_model_config(config_id: int) -> None:
    config = catalog.get_model_config(config_id)
    source_id = config.source_id
    try:
        from django.db import transaction

        with transaction.atomic():
            config.delete()
            source = AIModelSource.objects.filter(pk=source_id).first()
            if source is not None and source.api_key_encrypted and not source.configs.exists():
                source.delete()
    except ProtectedError as exc:
        labels = sorted({f"{obj._meta.verbose_name}「{obj}」" for obj in exc.protected_objects})
        raise ValueError("仍被" + "、".join(labels) + "使用，不能删除") from exc


def _quick_source_name() -> str:
    for _ in range(8):
        name = f"quick-{uuid.uuid4().hex[:8]}"
        if not AIModelSource.objects.filter(name=name).exists():
            return name
    raise ValueError("无法生成临时来源名")


def _require_api_url(base_url: str) -> str:
    text = str(base_url or "").strip()
    parts = urlsplit(text)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError("API 地址必须是 http:// 或 https:// 地址")
    return text


def _normalize_input_types(raw_input_types, *, default=None):
    if raw_input_types is None:
        return default
    cleaned = list(
        dict.fromkeys(
            str(item or "").strip() for item in raw_input_types if str(item or "").strip()
        )
    )
    if not cleaned:
        raise ValueError("请至少选择一种支持的输入")
    return cleaned


def _resolve_model_input_types(raw_mapping, raw_input_types, model_names: list[str]) -> dict:
    if raw_mapping is None:
        input_types = _normalize_input_types(raw_input_types, default=["text/plain"])
        return {name: list(input_types) for name in model_names}
    if not isinstance(raw_mapping, dict):
        raise ValueError("model_input_types 必须是按模型 ID 映射的对象")
    supplied = {str(key or "").strip(): value for key, value in raw_mapping.items()}
    unknown = sorted(set(supplied) - set(model_names))
    if unknown:
        raise ValueError(f"model_input_types 包含未选择的模型：{'、'.join(unknown)}")
    missing = [name for name in model_names if name not in supplied]
    if missing:
        raise ValueError(f"model_input_types 缺少模型：{'、'.join(missing)}")
    return {name: _normalize_input_types(supplied[name]) for name in model_names}


def _address_from_connection(connection: dict, field: str) -> str:
    if not field:
        return ""
    return str((connection or {}).get(field) or "")


def _resolve_formatter(raw_formatter, model_class: str, model_kind: str) -> str:
    text = str(raw_formatter or "").strip()
    if model_kind != "chat":
        if text:
            raise ValueError("向量模型不支持消息格式器")
        return ""
    if not text:
        return DEFAULT_FORMATTER_BY_MODEL_CLASS.get(model_class, "")
    if text not in FORMATTER_CHOICES:
        raise ValueError(f"不支持的格式器 {text!r}")
    return text


def quick_create_model_configs(data: dict) -> tuple[ModelSourceDTO, list[ModelConfigDTO]]:
    credential_type = str(data.get("credential_type") or "").strip()
    model_kind = str(data.get("model_kind") or "").strip()
    if model_kind not in credentials.SUPPORTED_MODEL_KINDS:
        raise ValueError("快速新建目前只支持聊天与向量模型")
    kinds = credentials.credential_kinds(credential_type)
    if model_kind not in kinds:
        raise ValueError(f"该 API 协议不支持 {model_kind} 模型")
    if credential_type not in credentials.QUICK_CREDENTIAL_TYPES[model_kind]:
        raise ValueError("当前只支持 DeepSeek、DashScope 与 OpenAI 兼容协议")

    api_key = str(data.get("api_key") or "").strip()
    if credentials.api_key_required(credential_type) and not api_key:
        raise ValueError("该 API 协议需要填写 API Key")

    address_field = credentials.credential_address_field(credential_type)
    base_url = _require_api_url(data.get("base_url") or "") if address_field else ""
    connection = {address_field: base_url} if address_field else {}

    model_names = list(
        dict.fromkeys(str(item or "").strip() for item in data.get("model_names") or [])
    )
    model_names = [item for item in model_names if item]
    if not model_names:
        raise ValueError("请选择或添加至少一个模型")
    if model_kind != "chat" and len(model_names) != 1:
        raise ValueError("该模型类型一次只能创建一个模型")
    model_input_types = _resolve_model_input_types(
        data.get("model_input_types"), data.get("input_types"), model_names
    )

    dimensions = data.get("dimensions") if model_kind == "embedding" else None
    if model_kind == "embedding":
        if not isinstance(dimensions, int) or isinstance(dimensions, bool) or dimensions <= 0:
            raise ValueError("向量维度必须是正整数")

    protocol_provider = credentials.provider_from_credential_type(credential_type)
    provider = credentials.normalize_provider_id(data.get("provider") or "") or protocol_provider
    source_name = _quick_source_name()
    secret_ref = f"{protocol_provider.upper()}_API_KEY#{uuid.uuid4().hex[:16]}"
    cleaned_connection = credentials.validate_source(credential_type, secret_ref, connection)
    cards = credentials.model_cards_by_name(credential_type, model_kind)
    model_class = credentials.default_model_class(credential_type, model_kind)
    formatter = _resolve_formatter(data.get("formatter"), model_class, model_kind)
    prepared: list[tuple[str, dict, str]] = []
    for model_name in model_names:
        card = cards.get(model_name) or {}
        prepared.append((model_name, card, model_class))

    from django.db import transaction

    with transaction.atomic():
        source = AIModelSource.objects.create(
            name=source_name,
            credential_type=credential_type,
            api_key_env=secret_ref,
            api_key_encrypted=encrypt_api_key(api_key) if api_key else "",
            api_key_hint=api_key_hint(api_key),
            connection=cleaned_connection,
            kinds=kinds,
        )
        configs: list[ModelConfigDTO] = []
        for model_name, card, prepared_class in prepared:
            config = AIModelConfig.objects.create(
                provider=provider,
                source=source,
                model_class=prepared_class,
                formatter=formatter,
                model_kind=model_kind,
                input_types=model_input_types[model_name],
                context_size=card.get("context_size"),
                enabled=True,
                voice="",
                dimensions=dimensions if model_kind == "embedding" else None,
                model_name=model_name,
            )
            configs.append(_to_dto(config))
        return _source_dto(source), configs


def quick_update_model_config(config_id: int, data: dict) -> ModelConfigDTO:
    config = catalog.get_model_config(config_id)
    requested_kind = str(data.get("model_kind") or "").strip()
    if requested_kind and requested_kind != config.model_kind:
        raise ValueError("模型类型不可修改")
    kind = str(config.model_kind or "").strip()
    if kind not in credentials.SUPPORTED_MODEL_KINDS:
        raise ValueError("快速更新目前只支持聊天与向量模型")

    source = config.source
    original_credential_type = source.credential_type
    original_connection = dict(source.connection or {})
    original_api_key_env = source.api_key_env
    credential_type = str(data.get("credential_type") or original_credential_type or "").strip()
    if not credential_type:
        raise ValueError("请选择 API 协议")
    kinds = credentials.credential_kinds(credential_type)
    if kind not in kinds:
        raise ValueError(f"该 API 协议不支持 {kind} 模型")
    if credential_type not in credentials.QUICK_CREDENTIAL_TYPES[kind]:
        raise ValueError("当前只支持 DeepSeek、DashScope 与 OpenAI 兼容协议")

    protocol_provider = credentials.provider_from_credential_type(credential_type)
    explicit_provider = credentials.normalize_provider_id(data.get("provider") or "")
    if explicit_provider:
        provider = explicit_provider
    elif "provider" in data:
        provider = protocol_provider
    elif credential_type != original_credential_type:
        provider = protocol_provider
    else:
        provider = config.provider or protocol_provider

    address_field = credentials.credential_address_field(credential_type)
    connection = dict(original_connection)
    if address_field:
        original_address = _address_from_connection(original_connection, address_field).strip()
        submitted_address = (
            str(data.get("base_url") or "").strip() if "base_url" in data else original_address
        )
        if credential_type != original_credential_type or submitted_address != original_address:
            base_url = _require_api_url(submitted_address)
            connection[address_field] = base_url
        elif submitted_address:
            base_url = _require_api_url(submitted_address)
            connection[address_field] = base_url
        else:
            base_url = ""
            connection.pop(address_field, None)
    else:
        base_url = str(data.get("base_url") or "").strip()
    api_key = str(data.get("api_key") or "").strip()
    credential_changed = (
        credential_type != original_credential_type
        or connection != original_connection
        or bool(api_key)
    )
    needs_key = credentials.api_key_required(credential_type)
    if credential_type != original_credential_type and needs_key and not api_key:
        raise ValueError("切换 API 协议时请填写新的 API 密钥")

    model_name = str(data.get("model_name") or config.model_name or "").strip()
    if not model_name:
        raise ValueError("模型名称不能为空")
    cards = credentials.model_cards_by_name(credential_type, kind)
    card = cards.get(model_name) or {}
    default_class = credentials.default_model_class(credential_type, kind)
    valid_classes = {
        str(getattr(item, "type", "") or "")
        for item in credentials.model_classes(credential_type, kind)
    }
    if (
        credential_type == original_credential_type
        and config.model_class
        and config.model_class in valid_classes
    ):
        model_class = config.model_class
    else:
        model_class = default_class
    raw_formatter = data.get("formatter")
    if kind != "chat":
        formatter = _resolve_formatter(raw_formatter, model_class, kind)
    elif "formatter" in data and str(raw_formatter or "").strip():
        formatter = _resolve_formatter(raw_formatter, model_class, kind)
    elif model_class == config.model_class and config.formatter:
        formatter = config.formatter
    else:
        formatter = _resolve_formatter("", model_class, kind)

    if kind == "embedding":
        dimensions = data.get("dimensions") if "dimensions" in data else config.dimensions
        if not isinstance(dimensions, int) or isinstance(dimensions, bool) or dimensions <= 0:
            raise ValueError("向量维度必须是正整数")
    else:
        dimensions = None

    api_key_env = original_api_key_env
    encrypted = source.api_key_encrypted
    hint = source.api_key_hint
    if api_key:
        api_key_env = f"{protocol_provider.upper()}_API_KEY#{uuid.uuid4().hex[:16]}"
        encrypted = encrypt_api_key(api_key)
        hint = api_key_hint(api_key)
    cleaned_connection = credentials.validate_source(credential_type, api_key_env, connection)

    if "input_types" in data and data.get("input_types") is not None:
        input_types = _normalize_input_types(data.get("input_types"))
    else:
        input_types = config.input_types
    meta_changed = model_name != config.model_name or credential_type != original_credential_type
    context_size = card.get("context_size") if meta_changed else config.context_size

    from django.db import transaction

    with transaction.atomic():
        share_count = (
            AIModelConfig.objects.filter(source_id=source.id).exclude(pk=config.pk).count()
        )
        if credential_changed and share_count > 0:
            final_source = AIModelSource.objects.create(
                name=_quick_source_name(),
                credential_type=credential_type,
                api_key_env=api_key_env,
                api_key_encrypted=encrypted,
                api_key_hint=hint,
                connection=cleaned_connection,
                kinds=kinds,
                sort_order=source.sort_order,
            )
        else:
            final_source = source
            if credential_changed:
                source.credential_type = credential_type
                source.connection = cleaned_connection
                source.kinds = kinds
                source.api_key_env = api_key_env
                source.api_key_encrypted = encrypted
                source.api_key_hint = hint
                source.save()
        config.provider = provider
        config.source = final_source
        config.model_class = model_class
        config.formatter = formatter
        config.model_kind = kind
        config.input_types = input_types
        config.context_size = context_size
        config.voice = config.voice if kind == "chat" else ""
        config.dimensions = dimensions
        config.model_name = model_name
        config.save()
        return _to_dto(config)
