from __future__ import annotations

import base64
import io

from dataclasses import dataclass

from django.db.models.deletion import ProtectedError
from PIL import Image

from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.model_config.services import catalog, credentials
from backend.apps.model_config.services.discover import discover_model_names

__all__ = [
    "ModelConfigDTO",
    "ModelSourceDTO",
    "count_model_configs",
    "create_model_config",
    "create_model_source",
    "delete_model_config",
    "delete_model_source",
    "discover_model_names",
    "find_by_api_key_env",
    "get_model_config",
    "get_model_source",
    "list_model_configs",
    "list_model_sources",
    "probe_image_data_url",
    "update_model_config",
    "update_model_source",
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
    source: str
    credential_type: str
    connection: dict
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

    def runtime_spec(self) -> dict:
        return {
            "model_kind": self.model_kind,
            "provider": self.provider,
            "credential_type": self.credential_type,
            "api_key_env": self.api_key_env,
            "connection": dict(self.connection or {}),
            "base_url": self.base_url,
            "model_class": self.model_class,
            "model_name": self.model_name,
            "parameters": dict(self.parameters or {}),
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


def _to_dto(config: AIModelConfig) -> ModelConfigDTO:
    credential_type = ""
    connection: dict = {}
    if config.source:
        source = catalog.list_model_sources().filter(name=config.source).first()
        if source is not None:
            credential_type = source.credential_type
            connection = dict(source.connection or {})
    if not credential_type:
        credential_type = f"{config.provider}_credential"
    if not connection and config.base_url:
        connection = {"base_url": config.base_url}
    return ModelConfigDTO(
        id=config.id,
        provider=config.provider,
        source=config.source,
        credential_type=credential_type,
        connection=connection,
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


def list_model_sources() -> list[ModelSourceDTO]:
    return [
        ModelSourceDTO(
            id=source.id,
            name=source.name,
            credential_type=source.credential_type,
            api_key_env=source.api_key_env,
            connection=dict(source.connection or {}),
            kinds=list(source.kinds or []),
            sort_order=source.sort_order,
        )
        for source in catalog.list_model_sources()
    ]


def get_model_source(source_id: int) -> ModelSourceDTO:
    source = catalog.get_model_source_by_id(source_id)
    return ModelSourceDTO(
        id=source.id,
        name=source.name,
        credential_type=source.credential_type,
        api_key_env=source.api_key_env,
        connection=dict(source.connection or {}),
        kinds=list(source.kinds or []),
        sort_order=source.sort_order,
    )


def _source_base_url(source) -> str:
    connection = dict(source.connection or {})
    return str(connection.get("base_url") or connection.get("host") or "")


def _sync_source_configs(source) -> None:
    provider = credentials.provider_from_credential_type(source.credential_type)
    AIModelConfig.objects.filter(source=source.name).update(
        provider=provider,
        api_key_env=source.api_key_env,
        base_url=_source_base_url(source),
    )


def create_model_source(data: dict) -> ModelSourceDTO:
    credential_type = str(data.get("credential_type") or "").strip()
    api_key_env = str(data.get("api_key_env") or "").strip()
    connection = credentials.validate_source(
        credential_type, api_key_env, data.get("connection") or {}
    )
    source = AIModelSource.objects.create(
        name=str(data["name"]).strip(),
        credential_type=credential_type,
        api_key_env=api_key_env,
        connection=connection,
        kinds=credentials.credential_kinds(credential_type),
        sort_order=int(data.get("sort_order") or 0),
    )
    return get_model_source(source.id)


def update_model_source(source_id: int, data: dict) -> ModelSourceDTO:
    source = catalog.get_model_source_by_id(source_id)
    old_name = source.name
    name = str(data.get("name") or source.name).strip()
    credential_type = str(data.get("credential_type") or source.credential_type).strip()
    api_key_env = str(
        data.get("api_key_env") if "api_key_env" in data else source.api_key_env
    ).strip()
    connection = credentials.validate_source(
        credential_type,
        api_key_env,
        data.get("connection") if "connection" in data else dict(source.connection or {}),
    )
    kinds = credentials.credential_kinds(credential_type)
    existing = list(
        AIModelConfig.objects.filter(source=old_name).values_list("model_kind", flat=True)
    )
    unsupported = sorted({kind for kind in existing if kind not in kinds})
    if unsupported:
        raise ValueError(f"该来源仍被 {'、'.join(unsupported)} 模型配置引用")
    source.name = name
    source.credential_type = credential_type
    source.api_key_env = api_key_env
    source.connection = connection
    source.kinds = kinds
    if "sort_order" in data and data["sort_order"] is not None:
        source.sort_order = int(data["sort_order"])
    source.save()
    if name != old_name:
        AIModelConfig.objects.filter(source=old_name).update(source=name)
    _sync_source_configs(source)
    return get_model_source(source.id)


def delete_model_source(source_id: int) -> None:
    source = catalog.get_model_source_by_id(source_id)
    if AIModelConfig.objects.filter(source=source.name).exists():
        raise ValueError("仍被模型配置使用，不能删除")
    source.delete()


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
        "source",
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
