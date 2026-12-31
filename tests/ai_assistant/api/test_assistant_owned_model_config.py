from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.api import publish_assistant
from backend.apps.ai_assistant.models import AIAssistant, AssistantModelConfig
from backend.apps.ai_assistant.services.assistant_models import runtime_spec_for_card
from backend.apps.ai_assistant.services.assistant_threads import _snapshot_for
from backend.apps.ai_assistant.views_drf import AgentModelOptionsView, AssistantViewSet
from backend.apps.model_config.models import AICredentialModel, AIModelCredential
from backend.apps.model_config.services.secrets import encrypt_api_key, resolve_secret
from engines.ae_harness.model_factory import build_model_instance

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_SECRET = "sk-owned-model-secret-5678"


def _author(name: str = "owned-model-author"):
    user = get_user_model().objects.create_user(
        username=name,
        password="pass",
        is_superuser=True,
    )
    return user


def _credential(name: str = "C2"):
    return AIModelCredential.objects.create(
        name=name,
        api_protocol="openai_compatible",
        base_url="https://gateway.example.test/v1",
        api_key_encrypted=encrypt_api_key(_SECRET),
        api_key_hint="5678",
    )


def _call(user, method: str, data=None, *, assistant_id: str | None = None):
    request = getattr(APIRequestFactory(), method)(
        "/api/ai/assistants/",
        data or {},
        format="json",
    )
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    if assistant_id:
        view = AssistantViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        )
        return view(request, assistant_id=assistant_id)
    return AssistantViewSet.as_view({"get": "list", "post": "create"})(request)


def _payload(model: AICredentialModel, **overrides):
    payload = {
        "display_name": "新模型助手",
        "credential_model_id": model.id,
        "model_parameters": {"temperature": 0.3, "max_tokens": 1024},
        "supports_text": True,
        "supports_image": True,
        "system_prompt": "你是执行者",
        "agent_kind": "executor",
        "tools": [],
    }
    payload.update(overrides)
    return payload


def test_assistant_uses_owned_model_config_cascade_and_runtime_parameters():
    author = _author()
    credential = _credential()
    model = AICredentialModel.objects.create(
        credential=credential,
        model_id="Qwen4-Max",
        model_kind="chat",
        model_class="openai_chat",
    )
    AICredentialModel.objects.create(
        credential=credential,
        model_id="text-embedding-v4",
        model_kind="embedding",
        model_class="openai_embedding",
    )

    request = APIRequestFactory().get("/api/ai/agent-model-options/")
    request.user_id = str(author.id)
    force_authenticate(request, user=author)
    options = AgentModelOptionsView.as_view()(request)
    assert options.status_code == 200
    assert len(options.data["credentials"]) == 1
    assert options.data["credentials"][0]["name"] == "C2"
    assert [item["model_id"] for item in options.data["credentials"][0]["models"]] == ["Qwen4-Max"]

    created = _call(author, "post", _payload(model))
    assert created.status_code == 201, created.data
    assistant_id = created.data["assistant_id"]
    assert "model_config_id" not in created.data
    assert created.data["credential_model_id"] == model.id
    assert created.data["credential_id"] == credential.id
    assert created.data["model_kind"] == "chat"
    assert created.data["model_class"] == "openai_chat"
    assert created.data["model_name"] == "Qwen4-Max"
    assert created.data["model_parameters"] == {"temperature": 0.3, "max_tokens": 1024}
    assert created.data["supports_text"] is True
    assert created.data["supports_image"] is True
    assert created.data["provider"] == "C2"
    assert created.data["base_url"] == "https://gateway.example.test/v1"
    assert _SECRET not in str(created.data)

    card = AIAssistant.objects.get(assistant_id=assistant_id)
    binding = AssistantModelConfig.objects.get(assistant=card)
    assert binding.credential_model_id == model.id
    assert binding.parameters == {"temperature": 0.3, "max_tokens": 1024}
    assert binding.supports_text is True
    assert binding.supports_image is True

    spec = runtime_spec_for_card(card)
    assert spec["model_kind"] == "chat"
    assert spec["credential_type"] == "openai_credential"
    assert spec["model_name"] == "Qwen4-Max"
    assert spec["model_class"] == "openai_chat"
    assert spec["parameters"] == {"temperature": 0.3, "max_tokens": 1024}
    assert spec["input_types"] == ["text/plain", "image/*"]
    assert spec["api_key_env"] == f"AICREDENTIAL#{credential.id}"
    assert _SECRET not in str(spec)
    assert resolve_secret(spec["api_key_env"]) == _SECRET

    built = build_model_instance(spec)
    assert built.model.model == "Qwen4-Max"
    assert built.model.parameters.temperature == 0.3
    assert built.model.parameters.max_tokens == 1024
    assert built.model.credential.api_key.get_secret_value() == _SECRET

    updated = _call(
        author,
        "patch",
        {
            "model_parameters": {"temperature": 0.7},
            "supports_text": True,
            "supports_image": False,
            "revision": card.revision,
        },
        assistant_id=assistant_id,
    )
    assert updated.status_code == 200, updated.data
    assert updated.data["model_parameters"] == {"temperature": 0.7}
    assert updated.data["supports_text"] is True
    assert updated.data["supports_image"] is False
    binding.refresh_from_db()
    assert binding.parameters == {"temperature": 0.7}
    assert AssistantModelConfig.objects.filter(assistant=card).count() == 1
    assert binding.supports_text is True
    assert binding.supports_image is False

    publish_assistant(card)
    card.refresh_from_db()
    snapshot = _snapshot_for(card)
    assert snapshot["parameters"] == {"temperature": 0.7}
    assert snapshot["input_types"] == ["text/plain"]
    assert snapshot["credential_model_id"] == model.id
    assert snapshot["api_key_env"] == f"AICREDENTIAL#{credential.id}"
    assert _SECRET not in str(snapshot)

    with pytest.raises(ProtectedError):
        model.delete()

    deleted = _call(author, "delete", assistant_id=assistant_id)
    assert deleted.status_code == 200
    assert not AIAssistant.objects.filter(assistant_id=assistant_id).exists()
    assert not AssistantModelConfig.objects.filter(assistant_id=card.pk).exists()
    assert AICredentialModel.objects.filter(pk=model.id).exists()
    assert AIModelCredential.objects.filter(pk=credential.id).exists()


def test_invalid_owned_model_config_and_parameters_are_rejected():
    author = _author("owned-model-invalid")
    credential = _credential("Invalid")
    embedding = AICredentialModel.objects.create(
        credential=credential,
        model_id="text-embedding-v4",
        model_kind="embedding",
        model_class="openai_embedding",
    )
    mistagged = AICredentialModel.objects.create(
        credential=credential,
        model_id="typo-model",
        model_kind="chat",
        model_class="openai_typo",
    )
    chat = AICredentialModel.objects.create(
        credential=credential,
        model_id="Qwen4-Max",
        model_kind="chat",
        model_class="openai_chat",
    )

    for payload in (
        _payload(embedding),
        _payload(mistagged),
        _payload(chat, model_parameters={"not_a_parameter": 1}),
        _payload(chat, model_parameters={"temperature": 9}),
        _payload(chat, supports_text=False, supports_image=False),
    ):
        response = _call(author, "post", payload)
        assert response.status_code == 400, response.data
    assert AIAssistant.objects.count() == 0
    assert AssistantModelConfig.objects.count() == 0


def test_assistant_modalities_are_owned_by_each_binding():
    author = _author("owned-model-modalities")
    credential = _credential("Modalities")
    model = AICredentialModel.objects.create(
        credential=credential,
        model_id="Qwen4-Max",
        model_kind="chat",
        model_class="openai_chat",
    )
    text_only = _call(
        author,
        "post",
        _payload(model, supports_text=True, supports_image=False),
    )
    image_only = _call(
        author,
        "post",
        _payload(model, supports_text=False, supports_image=True),
    )
    assert text_only.status_code == 201, text_only.data
    assert image_only.status_code == 201, image_only.data
    assert text_only.data["supports_text"] is True
    assert text_only.data["supports_image"] is False
    assert image_only.data["supports_text"] is False
    assert image_only.data["supports_image"] is True

    first_card = AIAssistant.objects.get(assistant_id=text_only.data["assistant_id"])
    second_card = AIAssistant.objects.get(assistant_id=image_only.data["assistant_id"])
    first_spec = runtime_spec_for_card(first_card)
    second_spec = runtime_spec_for_card(second_card)
    assert first_spec["input_types"] == ["text/plain"]
    assert second_spec["input_types"] == ["image/*"]
