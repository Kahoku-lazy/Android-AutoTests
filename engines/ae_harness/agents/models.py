from __future__ import annotations

from dataclasses import dataclass

from agentscope.model import ChatModelBase
from pydantic import BaseModel, ConfigDict, Field

from ..env import load_secret
from ..model_factory import (
    DeepSeekToolChoiceChatModel,
    OpenAIGatewayChatModel,
    OpenAIGatewayFormatter,
    ThinkingToolChoiceGuard,
    build_model_instance,
    is_thinking_tool_choice_rejection,
)

__all__ = [
    "ChatModel",
    "CreatedModel",
    "DeepSeekToolChoiceChatModel",
    "OpenAIGatewayChatModel",
    "OpenAIGatewayFormatter",
    "ThinkingToolChoiceGuard",
    "build_model",
    "create_model",
    "is_thinking_tool_choice_rejection",
    "load_secret",
]


class ChatModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)

    provider: str
    api_key: str = ""
    model_name: str = Field(min_length=1)
    base_url: str = ""


@dataclass(frozen=True)
class CreatedModel:
    model: ChatModelBase
    api_key_env: str


def _attach_ref(model, config_id, provider, model_class: str = ""):
    model.platform_ref = {
        "provider": provider,
        "model_class": model_class or type(model).__name__,
        "model_config_id": config_id,
    }
    return model


def create_model(
    provider: str,
    api_key_env: str,
    model_name: str,
    base_url: str = "",
    *,
    stream: bool = True,
    max_retries: int = 1,
    input_types: list[str] | None = None,
    parameters: dict | None = None,
    model_config_id: int | None = None,
    model_class: str = "",
    credential_type: str = "",
    connection: dict | None = None,
) -> CreatedModel:
    entry = ChatModel.model_validate(
        {
            "provider": provider,
            "api_key": api_key_env,
            "model_name": model_name,
            "base_url": base_url,
        }
    )
    created = build_model_instance(
        {
            "model_kind": "chat",
            "provider": entry.provider,
            "credential_type": credential_type,
            "api_key_env": entry.api_key,
            "model_name": entry.model_name,
            "base_url": entry.base_url,
            "connection": dict(connection or {}),
            "model_class": model_class,
            "stream": stream,
            "max_retries": max_retries,
            "input_types": input_types,
            "parameters": parameters,
        }
    )
    return CreatedModel(
        model=_attach_ref(created.model, model_config_id, entry.provider),
        api_key_env=entry.api_key,
    )


def build_model(spec: dict):
    created = build_model_instance(spec)
    provider = str(spec.get("provider") or "").strip()
    if not provider:
        provider = str(spec.get("credential_type") or "").removesuffix("_credential")
    return _attach_ref(
        created.model,
        spec.get("model_config_id"),
        provider,
        str(spec.get("model_class") or ""),
    )
