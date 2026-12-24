from __future__ import annotations

import io

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import resolve
from PIL import Image
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.api import grant_assistant_author
from backend.apps.ai_assistant.views_drf import AssistantAvatarView, AssistantViewSet
from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.shared.users import OPERATOR_GROUP

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (10, 80, 40)).save(buffer, format="PNG")
    return buffer.getvalue()


def _config() -> AIModelConfig:
    source, _ = AIModelSource.objects.get_or_create(
        name="DEEPSEEK",
        defaults={
            "credential_type": "deepseek_credential",
            "api_key_env": "DEEPSEEK_API_KEY",
            "connection": {"base_url": "https://api.deepseek.com"},
            "kinds": ["chat"],
        },
    )
    return AIModelConfig.objects.create(
        provider="deepseek",
        source=source,
        model_name="deepseek-flash",
    )


def _payload(config: AIModelConfig, **overrides):
    payload = {
        "display_name": "小助",
        "model_config_id": config.id,
        "system_prompt": "你是执行者",
        "agent_kind": "executor",
        "tools": [],
    }
    payload.update(overrides)
    return payload


def _operator():
    user = get_user_model().objects.create_user(username="ops-assistant", password="pass")
    user.groups.add(Group.objects.create(name=OPERATOR_GROUP))
    return user


def _author(name: str = "author-assistant"):
    user = get_user_model().objects.create_user(username=name, password="pass", is_superuser=True)
    grant_assistant_author(user.id)
    return user


def _user():
    return get_user_model().objects.create_user(username="plain-assistant", password="pass")


def call(user, method, data=None, *, action="list", assistant_id=None, files=None):
    factory = APIRequestFactory()
    request = getattr(factory, method)(
        "/api/ai/assistants/",
        data or {},
        format="multipart" if files else "json",
    )
    if files:
        request = getattr(factory, method)("/api/ai/assistants/", {**(data or {}), **files})
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    if assistant_id:
        view = AssistantViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        )
        return view(request, assistant_id=assistant_id)
    view = AssistantViewSet.as_view({"get": action, "post": "create"})
    return view(request)


def test_routes_resolve():
    assert resolve("/api/ai/assistants/").func.cls is AssistantViewSet
    assert resolve("/api/ai/assistants/20261116_K3M/").func.cls is AssistantViewSet
    assert resolve("/api/ai/assistants/20261116_K3M/avatar/").func.cls is AssistantAvatarView


def test_author_create_returns_201_without_avatar_body():
    config = _config()
    response = call(_author(), "post", _payload(config))
    assert response.status_code == 201
    assert response.data["display_name"] == "小助"
    assert response.data["model_name"] == "deepseek-flash"
    assert response.data["agent_kind"] == "executor"
    assert response.data["system_prompt"] == "你是执行者"
    assert "avatar" not in response.data
    assert response.data["has_avatar"] is False


def test_operator_create_is_403_and_writes_nothing():
    config = _config()
    response = call(_operator(), "post", _payload(config))
    assert response.status_code == 403
    assert response.renderer_context["view"].get_queryset().count() == 0


def test_plain_user_create_is_403():
    config = _config()
    response = call(_user(), "post", _payload(config))
    assert response.status_code == 403


def test_anonymous_list_is_401(client):
    response = client.get("/api/ai/assistants/")
    assert response.status_code == 401


def test_unknown_assistant_is_404():
    user = _user()
    factory = APIRequestFactory()
    request = factory.get("/api/ai/assistants/20261116_ZZZ/")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    response = AssistantViewSet.as_view({"get": "retrieve"})(request, assistant_id="20261116_ZZZ")
    assert response.status_code == 404


def test_delete_rejects_assistant_bound_by_workflow_and_names_it():
    from backend.apps.ai_assistant.models import AIAssistant, AISopWorkflow

    config = _config()
    author = _author("author-delete-bound")
    created = call(author, "post", _payload(config))
    assistant_id = created.data["assistant_id"]
    AISopWorkflow.objects.create(
        name="登录回归",
        executor_assistant_id=assistant_id,
        verifier_assistant_id=assistant_id,
    )

    response = call(author, "delete", assistant_id=assistant_id)

    assert response.status_code == 400
    assert "登录回归" in str(response.data)
    assert AIAssistant.objects.filter(assistant_id=assistant_id).exists()


def test_delete_removes_unbound_assistant():
    from backend.apps.ai_assistant.models import AIAssistant

    config = _config()
    author = _author("author-delete-free")
    created = call(author, "post", _payload(config))
    assistant_id = created.data["assistant_id"]

    response = call(author, "delete", assistant_id=assistant_id)

    assert response.status_code == 200
    assert not AIAssistant.objects.filter(assistant_id=assistant_id).exists()


def _avatar(user, assistant_id: str):
    factory = APIRequestFactory()
    request = factory.get(f"/api/ai/assistants/{assistant_id}/avatar/")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return AssistantAvatarView.as_view()(request, assistant_id=assistant_id)


def test_avatar_endpoint_returns_body():
    config = _config()
    author = _author()
    created = call(
        author,
        "post",
        _payload(config),
        files={"avatar": io.BytesIO(_png())},
    )
    assert created.status_code == 201
    response = _avatar(author, created.data["assistant_id"])
    assert response.status_code == 200
    assert response.data["avatar"]
    listed = call(_author("author-assistant-list"), "get")
    assert "avatar" not in listed.data[0]


def test_draft_avatar_is_hidden_from_plain_user():
    from backend.apps.ai_assistant.models import AIAssistant

    config = _config()
    created = call(
        _author("author-draft-avatar"),
        "post",
        _payload(config, display_name="草稿头像"),
        files={"avatar": io.BytesIO(_png())},
    )
    plain = _user()

    hidden = _avatar(plain, created.data["assistant_id"])
    assert hidden.status_code == 404
    assert "avatar" not in hidden.data

    card = AIAssistant.objects.get(assistant_id=created.data["assistant_id"])
    card.release_state = "published"
    card.save(update_fields=["release_state"])

    visible = _avatar(plain, created.data["assistant_id"])
    assert visible.status_code == 200
    assert visible.data["avatar"]


def test_create_with_skill_roundtrip():
    from backend.apps.ai_assistant.models import AIAssistant

    config = _config()
    author = _author("author-skill")
    response = call(author, "post", _payload(config, skills=["device-management"]))

    assert response.status_code == 201
    assert response.data["skills"] == ["device-management"]
    card = AIAssistant.objects.get(assistant_id=response.data["assistant_id"])
    assert card.skills == ["device-management"]


def test_unknown_skill_is_rejected_and_keeps_old_list():
    from backend.apps.ai_assistant.models import AIAssistant

    config = _config()
    author = _author("author-bad-skill")
    created = call(author, "post", _payload(config, skills=["device-management"]))
    assistant_id = created.data["assistant_id"]

    response = call(
        author,
        "patch",
        _payload(config, skills=["nope"], revision=created.data["revision"]),
        assistant_id=assistant_id,
    )

    assert response.status_code == 400
    assert "nope" in str(response.data)
    assert AIAssistant.objects.get(assistant_id=assistant_id).skills == ["device-management"]


def test_avatar_with_oversized_pixels_is_rejected(monkeypatch):
    from django.core.files.uploadedfile import SimpleUploadedFile

    from backend.apps.ai_assistant.services import assistant_cards

    monkeypatch.setattr(assistant_cards, "AVATAR_MAX_PIXELS", 10)
    config = _config()

    response = call(
        _author(),
        "post",
        _payload(config),
        files={"avatar": SimpleUploadedFile("avatar.png", _png())},
    )

    assert response.status_code == 400
    assert "像素过大" in str(response.data)


def test_stale_revision_patch_is_409_and_keeps_first_edit():
    from backend.apps.ai_assistant.models import AIAssistant as Model

    config = _config()
    author = _author()
    created = call(author, "post", _payload(config))
    assistant_id = created.data["assistant_id"]
    revision = created.data["revision"]

    first = call(
        author,
        "patch",
        {"display_name": "第一次", "revision": revision},
        assistant_id=assistant_id,
    )
    stale = call(
        author,
        "patch",
        {"display_name": "第二次", "revision": revision},
        assistant_id=assistant_id,
    )

    assert first.status_code == 200
    assert stale.status_code == 409
    assert Model.objects.get(assistant_id=assistant_id).display_name == "第一次"


def test_create_retries_after_duplicate_assistant_id(monkeypatch):
    from django.db import IntegrityError

    from backend.apps.ai_assistant import api as assistant_api
    from backend.apps.ai_assistant.models import AIAssistant as Model
    from backend.apps.ai_assistant.services import assistant_cards

    config = _config()
    Model.objects.create(assistant_id="DUP-ID", display_name="占位", marker="teal")
    candidates = iter(["DUP-ID", "NEW-ID"])
    monkeypatch.setattr(
        assistant_cards, "generate_unique_assistant_id", lambda _taken: next(candidates)
    )
    manager = type(Model.objects)
    original = manager.create
    calls = {"n": 0}

    def flaky(self, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            raise IntegrityError("duplicate assistant_id")
        return original(self, **kwargs)

    monkeypatch.setattr(manager, "create", flaky)
    created = assistant_api.create_assistant("并发助手", config.id, "提示词", "executor")

    assert created.assistant_id == "NEW-ID"
    assert Model.objects.filter(display_name="并发助手").count() == 1


def test_create_propagates_non_id_integrity_error(monkeypatch):
    from django.db import IntegrityError

    from backend.apps.ai_assistant import api as assistant_api
    from backend.apps.ai_assistant.models import AIAssistant as Model

    config = _config()
    manager = type(Model.objects)

    def broken(self, **kwargs):
        raise IntegrityError("FOREIGN KEY constraint failed")

    monkeypatch.setattr(manager, "create", broken)
    with pytest.raises(IntegrityError):
        assistant_api.create_assistant("坏约束", config.id, "提示词", "executor")
    assert Model.objects.filter(display_name="坏约束").count() == 0
