from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.api import grant_assistant_author, grant_model_use
from backend.apps.ai_assistant.models import AIAssistant
from backend.apps.ai_assistant.views_drf import AssistantViewSet
from backend.apps.model_config.models import AIModelConfig, AIModelSource

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _user(name: str, *, author: bool = False, superuser: bool = False):
    user = get_user_model().objects.create_user(
        username=name, password="pass", is_superuser=superuser
    )
    if author:
        grant_assistant_author(user.id)
    return user


def _config(name: str = "deepseek-agent", kind: str = "chat") -> AIModelConfig:
    source_name = "DEEPSEEK" if kind == "chat" else "DASHSCOPE"
    credential_type = "deepseek_credential" if kind == "chat" else "dashscope_credential"
    api_key_env = "DEEPSEEK_API_KEY" if kind == "chat" else "DASHSCOPE_API_KEY"
    source, _ = AIModelSource.objects.get_or_create(
        name=source_name,
        defaults={
            "credential_type": credential_type,
            "api_key_env": api_key_env,
            "connection": {"base_url": "https://api.example.test"},
            "kinds": ["chat"] if kind == "chat" else ["embedding"],
        },
    )
    return AIModelConfig.objects.create(
        provider="deepseek" if kind == "chat" else "dashscope",
        source=source,
        model_kind=kind,
        model_name=name,
    )


def _payload(config: AIModelConfig | None, **overrides):
    payload = {
        "display_name": "小助",
        "model_config_id": config.id if config else None,
        "system_prompt": "你是执行者",
        "agent_kind": "executor",
        "tools": [],
    }
    payload.update(overrides)
    return payload


def _call(user, method: str, data=None, *, assistant_id: str | None = None):
    factory = APIRequestFactory()
    request = getattr(factory, method)("/api/ai/assistants/", data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    if assistant_id:
        view = AssistantViewSet.as_view({"patch": "partial_update", "get": "retrieve"})
        return view(request, assistant_id=assistant_id)
    return AssistantViewSet.as_view({"get": "list", "post": "create"})(request)


def test_create_saves_agent_fields():
    author = _user("agent-author", author=True, superuser=True)
    config = _config()

    response = _call(author, "post", _payload(config))

    assert response.status_code == 201
    assert response.data["model_config_id"] == config.id
    assert response.data["model_name"] == "deepseek-agent"
    assert response.data["agent_kind"] == "executor"
    assert response.data["system_prompt"] == "你是执行者"
    assert "role_id" not in response.data
    card = AIAssistant.objects.get(assistant_id=response.data["assistant_id"])
    assert card.model_config_id == config.id
    assert card.system_prompt == "你是执行者"
    assert card.agent_kind == "executor"


def test_create_requires_model_and_kind():
    author = _user("agent-author-missing", author=True)

    no_model = _call(author, "post", _payload(None))
    no_kind = _call(
        author,
        "post",
        _payload(_config("deepseek-no-kind"), agent_kind=""),
    )

    assert no_model.status_code == 400
    assert no_kind.status_code == 400
    assert AIAssistant.objects.count() == 0


def test_non_chat_model_is_rejected():
    author = _user("agent-author-tts", author=True, superuser=True)
    config = _config("qwen-tts-agent", "tts")

    response = _call(author, "post", _payload(config))

    assert response.status_code == 400
    assert AIAssistant.objects.count() == 0


def test_author_outside_grant_is_rejected():
    author = _user("agent-author-grant", author=True)
    allowed = _config("deepseek-allowed")
    hidden = _config("deepseek-hidden")
    grant_model_use(author.id, allowed.id)

    response = _call(author, "post", _payload(hidden))

    assert response.status_code == 403
    assert AIAssistant.objects.count() == 0


def test_prompt_edit_returns_published_to_draft():
    author = _user("agent-author-prompt", author=True, superuser=True)
    config = _config()
    created = _call(author, "post", _payload(config))
    card = AIAssistant.objects.get(assistant_id=created.data["assistant_id"])
    card.release_state = "published"
    card.save(update_fields=["release_state"])

    response = _call(
        author,
        "patch",
        {"system_prompt": "新提示词", "revision": card.revision},
        assistant_id=card.assistant_id,
    )

    assert response.status_code == 200
    card.refresh_from_db()
    assert card.system_prompt == "新提示词"
    assert card.release_state == "draft"


def test_display_name_edit_keeps_published():
    author = _user("agent-author-name", author=True, superuser=True)
    config = _config()
    created = _call(author, "post", _payload(config))
    card = AIAssistant.objects.get(assistant_id=created.data["assistant_id"])
    card.release_state = "published"
    card.save(update_fields=["release_state"])

    response = _call(
        author,
        "patch",
        {"display_name": "新名字", "revision": card.revision},
        assistant_id=card.assistant_id,
    )

    assert response.status_code == 200
    card.refresh_from_db()
    assert card.release_state == "published"


def test_list_exposes_model_fields_not_role():
    author = _user("agent-author-list", author=True, superuser=True)
    config = _config()
    _call(author, "post", _payload(config))

    response = _call(author, "get")

    assert response.status_code == 200
    row = response.data[0]
    assert row["model_name"] == "deepseek-agent"
    assert row["agent_kind"] == "executor"
    assert "role_id" not in row
    assert "role_name" not in row


def test_plain_user_cannot_create():
    response = _call(_user("agent-plain"), "post", _payload(_config()))

    assert response.status_code == 403
    assert AIAssistant.objects.count() == 0
