from __future__ import annotations

from backend.apps.ai_assistant.models import AssistantModelConfig
from backend.apps.model_config import api as model_config_api

__all__ = ["get_owned_model_config", "runtime_spec_for_card"]


def get_owned_model_config(card) -> AssistantModelConfig | None:
    return (
        AssistantModelConfig.objects.select_related("credential_model")
        .filter(assistant_id=card.pk)
        .first()
    )


def runtime_spec_for_card(card) -> dict:
    binding = get_owned_model_config(card)
    if binding is None:
        raise LookupError("助手没有模型配置")
    return model_config_api.resolve_agent_chat_runtime_spec(
        binding.credential_model_id,
        binding.parameters,
        supports_text=binding.supports_text,
        supports_image=binding.supports_image,
    )
