from __future__ import annotations

from django.db.models import QuerySet

from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.model_config.services import credentials


def get_model_config(config_id: int) -> AIModelConfig:
    config = AIModelConfig.objects.filter(id=int(config_id)).first()
    if config is None:
        raise LookupError("所选模型配置不存在")
    return config


def list_model_configs(model_kind: str = "") -> QuerySet[AIModelConfig]:
    configs = AIModelConfig.objects.order_by("api_key_env", "model_name", "id")
    if model_kind:
        configs = configs.filter(model_kind=model_kind)
    return configs


def list_model_sources() -> QuerySet[AIModelSource]:
    return AIModelSource.objects.order_by("sort_order", "id")


def get_model_source(name: str) -> AIModelSource:
    source = AIModelSource.objects.filter(name=str(name or "").strip()).first()
    if source is None:
        raise ValueError("模型来源不存在")
    return source


def get_model_source_by_id(source_id: int) -> AIModelSource:
    source = AIModelSource.objects.filter(id=int(source_id)).first()
    if source is None:
        raise LookupError("模型来源不存在")
    return source


def resolve_source_fields(name: str, model_kind: str) -> tuple[AIModelSource, str]:
    source = get_model_source(name)
    kind = str(model_kind or "chat")
    supported = credentials.credential_kinds(source.credential_type)
    if kind not in supported:
        raise ValueError(f"{source.name} 不支持 {kind} 模型")
    provider = credentials.provider_from_credential_type(source.credential_type)
    return source, provider


def find_by_api_key_env(api_key_env: str) -> AIModelConfig | None:
    return AIModelConfig.objects.filter(api_key_env=api_key_env).order_by("id").first()


def prepare_model_config(data: dict) -> dict:
    return {
        "provider": data["provider"],
        "source": data.get("source") or "",
        "model_class": data.get("model_class") or "",
        "model_kind": data.get("model_kind") or "chat",
        "parameters": data.get("parameters") or {},
        "input_types": data.get("input_types"),
        "context_size": data.get("context_size"),
        "enabled": data.get("enabled", True),
        "voice": data.get("voice") or "",
        "api_key_env": data["api_key_env"],
        "base_url": data.get("base_url") or "",
        "model_name": data["model_name"],
        "dimensions": data.get("dimensions"),
    }
