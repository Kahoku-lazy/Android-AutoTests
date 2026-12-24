from __future__ import annotations

from django.db.models import QuerySet

from backend.apps.model_config.models import AIModelConfig


def get_model_config(config_id: int) -> AIModelConfig:
    config = AIModelConfig.objects.select_related("source").filter(id=int(config_id)).first()
    if config is None:
        raise LookupError("所选模型配置不存在")
    return config


def list_model_configs(model_kind: str = "") -> QuerySet[AIModelConfig]:
    configs = AIModelConfig.objects.select_related("source").order_by(
        "source__api_key_env", "model_name", "id"
    )
    if model_kind:
        configs = configs.filter(model_kind=model_kind)
    return configs


def find_by_api_key_env(api_key_env: str) -> AIModelConfig | None:
    return (
        AIModelConfig.objects.select_related("source")
        .filter(source__api_key_env=api_key_env)
        .order_by("id")
        .first()
    )
