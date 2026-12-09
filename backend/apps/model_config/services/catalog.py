from __future__ import annotations

from django.db.models import QuerySet

from backend.apps.model_config.models import AIModelConfig


def _get_model_config(config_id: int) -> AIModelConfig:
    config = AIModelConfig.objects.filter(id=int(config_id)).first()
    if config is None:
        raise LookupError("所选模型配置不存在")
    return config


def _list_model_configs(model_kind: str = "") -> QuerySet[AIModelConfig]:
    configs = AIModelConfig.objects.order_by("api_key_env", "model_name", "id")
    if model_kind:
        configs = configs.filter(model_kind=model_kind)
    return configs


def _find_by_api_key_env(api_key_env: str) -> AIModelConfig | None:
    return AIModelConfig.objects.filter(api_key_env=api_key_env).order_by("id").first()


def prepare_model_config(data: dict) -> dict:
    return {
        "provider": data["provider"],
        "api_protocol": data.get("api_protocol") or "",
        "model_kind": data.get("model_kind") or "chat",
        "voice": data.get("voice") or "",
        "api_key_env": data["api_key_env"],
        "base_url": data.get("base_url") or "",
        "model_name": data["model_name"],
        "dimensions": data.get("dimensions"),
    }
