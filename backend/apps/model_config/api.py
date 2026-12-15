from __future__ import annotations

import base64
import io

from dataclasses import dataclass

from django.db.models.deletion import ProtectedError
from PIL import Image

from backend.apps.model_config.models import AIModelConfig
from backend.apps.model_config.services import catalog
from backend.apps.model_config.services.discover import discover_model_names

__all__ = [
    "ModelConfigDTO",
    "count_model_configs",
    "create_model_config",
    "delete_model_config",
    "discover_model_names",
    "find_by_api_key_env",
    "get_model_config",
    "list_model_configs",
    "probe_image_data_url",
    "update_model_config",
]


def probe_image_data_url() -> str:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (220, 30, 30)).save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


@dataclass(frozen=True)
class ModelConfigDTO:
    id: int
    provider: str
    api_key_env: str
    model_class: str
    model_kind: str
    parameters: dict
    input_types: list | None
    context_size: int | None
    enabled: bool
    voice: str
    dimensions: int | None
    base_url: str
    model_name: str


def _to_dto(config: AIModelConfig) -> ModelConfigDTO:
    return ModelConfigDTO(
        id=config.id,
        provider=config.provider,
        api_key_env=config.api_key_env,
        model_class=config.model_class,
        model_kind=config.model_kind,
        parameters=dict(config.parameters or {}),
        input_types=config.input_types,
        context_size=config.context_size,
        enabled=config.enabled,
        voice=config.voice,
        dimensions=config.dimensions,
        base_url=config.base_url,
        model_name=config.model_name,
    )


def get_model_config(config_id: int) -> ModelConfigDTO:
    return _to_dto(catalog.get_model_config(config_id))


def list_model_configs(model_kind: str = "") -> list[ModelConfigDTO]:
    return [_to_dto(config) for config in catalog.list_model_configs(model_kind)]


def count_model_configs() -> int:
    return AIModelConfig.objects.count()


def find_by_api_key_env(api_key_env: str) -> ModelConfigDTO | None:
    config = catalog.find_by_api_key_env(api_key_env)
    return _to_dto(config) if config is not None else None


def create_model_config(data: dict) -> ModelConfigDTO:
    return _to_dto(AIModelConfig.objects.create(**catalog.prepare_model_config(data)))


def update_model_config(config_id: int, data: dict) -> ModelConfigDTO:
    config = catalog.get_model_config(config_id)
    nullable = {"input_types", "context_size", "dimensions"}
    for field in (
        "provider",
        "model_class",
        "model_kind",
        "parameters",
        "input_types",
        "context_size",
        "enabled",
        "voice",
        "api_key_env",
        "base_url",
        "model_name",
        "dimensions",
    ):
        if field in data and (data[field] is not None or field in nullable):
            setattr(config, field, data[field])
    config.save()
    return _to_dto(config)


def delete_model_config(config_id: int) -> None:
    config = catalog.get_model_config(config_id)
    try:
        config.delete()
    except ProtectedError as exc:
        labels = sorted({f"{obj._meta.verbose_name}「{obj}」" for obj in exc.protected_objects})
        raise ValueError("仍被" + "、".join(labels) + "使用，不能删除") from exc
