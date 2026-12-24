from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ..model_factory import build_model_instance
from .config import EmbeddingModelSpec

__all__ = ["CreatedEmbedding", "create_embedding_model"]


@dataclass(frozen=True)
class CreatedEmbedding:
    model: Any
    api_key_env: str
    dimensions: int
    model_config_id: int | None = None
    billing_provider: str = ""


def create_embedding_model(
    spec: EmbeddingModelSpec,
    *,
    environ: Mapping[str, str] | None = None,
) -> CreatedEmbedding:
    created = build_model_instance(
        {
            "model_kind": "embedding",
            "provider": spec.provider,
            "credential_type": spec.credential_type,
            "api_key_env": spec.api_key,
            "model_name": spec.model_name,
            "model_class": spec.model_class,
            "base_url": spec.base_url,
            "connection": spec.connection,
            "dimensions": spec.dimensions,
            "parameters": spec.parameters,
        },
        environ=environ,
    )
    return CreatedEmbedding(
        model=created.model,
        api_key_env=spec.api_key,
        dimensions=spec.dimensions,
        model_config_id=spec.model_config_id,
        billing_provider=spec.billing_provider,
    )
