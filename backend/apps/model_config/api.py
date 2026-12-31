from __future__ import annotations

from utils.model_provider import billing_provider_from_credential_type

from .services import api_credentials

__all__ = [
    "billing_provider_from_credential_type",
    "count_model_configs",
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


def count_model_configs() -> int:
    return api_credentials.count_credential_models()


def get_credential_model(model_pk: int):
    return api_credentials.get_credential_model(model_pk)


def discover_api_models(api_protocol: str, base_url: str, api_key: str) -> list[dict]:
    return api_credentials.discover_api_models(api_protocol, base_url, api_key)


def list_agent_chat_options() -> list[dict]:
    return api_credentials.list_agent_chat_options()


def list_credential_models(model_kind: str = "") -> list[dict]:
    return api_credentials.list_credential_models(model_kind)


def create_api_credential(data: dict):
    return api_credentials.create_api_credential(data)


def update_credential_model_classification(model_pk: int, data: dict):
    return api_credentials.update_credential_model_classification(model_pk, data)


def delete_credential_model(model_pk: int) -> dict:
    return api_credentials.delete_credential_model(model_pk)


def resolve_runtime_spec(
    credential_model_id: int,
    parameters: dict | None = None,
    *,
    supports_text: bool = True,
    supports_image: bool = False,
) -> dict:
    return api_credentials.resolve_runtime_spec(
        credential_model_id,
        parameters,
        supports_text=supports_text,
        supports_image=supports_image,
    )


def resolve_agent_chat_runtime_spec(
    credential_model_id: int,
    parameters: dict | None = None,
    *,
    supports_text: bool = True,
    supports_image: bool = False,
) -> dict:
    return api_credentials.resolve_agent_chat_runtime_spec(
        credential_model_id,
        parameters,
        supports_text=supports_text,
        supports_image=supports_image,
    )
