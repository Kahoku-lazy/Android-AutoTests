from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import Resolver404, resolve
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant import api as assistant_api
from backend.apps.ai_assistant.models import AIAssistant, ModelUseGrant
from backend.apps.ai_assistant.views_drf import AssistantViewSet, ModelOptionsView
from backend.apps.knowledge_search.models import RetrievalSettings
from backend.apps.model_config.models import AIModelConfig
from backend.apps.model_config.views import ModelConfigDiscoverView, ModelConfigViewSet
from backend.shared.users import OPERATOR_GROUP

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _user(name: str, *, superuser: bool = False, operator: bool = False):
    user = get_user_model().objects.create_user(
        username=name,
        password="pass",
        is_superuser=superuser,
    )
    if operator:
        user.groups.add(Group.objects.get_or_create(name=OPERATOR_GROUP)[0])
    return user


def _config(name: str = "deepseek-catalog", kind: str = "chat") -> AIModelConfig:
    return AIModelConfig.objects.create(
        provider="deepseek" if kind == "chat" else "dashscope",
        api_key_env="DEEPSEEK_API_KEY" if kind == "chat" else "DASHSCOPE_API_KEY",
        model_kind=kind,
        model_name=name,
        base_url="https://api.example.test",
    )


def _call(user, method: str, path: str, data=None, *, view=None, query="", **kwargs):
    factory = APIRequestFactory()
    request = getattr(factory, method)(path + query, data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return view(request, **kwargs)


def test_non_operator_cannot_list_or_write_models():
    plain = _user("catalog-plain")
    config = _config()

    listed = _call(
        plain,
        "get",
        "/api/model-configs/",
        view=ModelConfigViewSet.as_view({"get": "list"}),
    )
    created = _call(
        plain,
        "post",
        "/api/model-configs/",
        {
            "provider": "deepseek",
            "api_protocol": "deepseek",
            "api_key_env": "DEEPSEEK_API_KEY",
            "model_name": "should-not-create",
            "base_url": "https://api.example.test",
        },
        view=ModelConfigViewSet.as_view({"post": "create"}),
    )

    assert listed.status_code == 403
    assert created.status_code == 403
    assert AIModelConfig.objects.count() == 1
    assert AIModelConfig.objects.filter(pk=config.pk).exists()


def test_delete_model_in_use_by_assistant_is_rejected():
    operator = _user("catalog-operator", operator=True)
    config = _config()
    AIAssistant.objects.create(
        assistant_id="20261130cat",
        display_name="目录引用助手",
        marker="teal",
        model_config=config,
        system_prompt="",
        agent_kind="executor",
        tools=[],
    )

    response = _call(
        operator,
        "delete",
        f"/api/model-configs/{config.id}/",
        view=ModelConfigViewSet.as_view({"delete": "destroy"}),
        pk=config.id,
    )

    assert response.status_code == 400
    assert "助手名片" in str(response.data)
    assert AIModelConfig.objects.filter(pk=config.pk).exists()


def test_delete_model_in_use_by_retrieval_is_rejected():
    operator = _user("catalog-operator-2", operator=True)
    config = _config("text-embedding-catalog", kind="embedding")
    RetrievalSettings.objects.create(embedding_model_id=config.id)

    response = _call(
        operator,
        "delete",
        f"/api/model-configs/{config.id}/",
        view=ModelConfigViewSet.as_view({"delete": "destroy"}),
        pk=config.id,
    )

    assert response.status_code == 400
    assert "知识库检索配置" in str(response.data)
    assert AIModelConfig.objects.filter(pk=config.pk).exists()


def test_delete_unreferenced_model_cascades_grants():
    operator = _user("catalog-operator-3", operator=True)
    config = _config("unreferenced-catalog")
    ModelUseGrant.objects.create(user_id=operator.id, model_config=config)

    response = _call(
        operator,
        "delete",
        f"/api/model-configs/{config.id}/",
        view=ModelConfigViewSet.as_view({"delete": "destroy"}),
        pk=config.id,
    )

    assert response.status_code == 200
    assert not AIModelConfig.objects.filter(pk=config.pk).exists()
    assert not ModelUseGrant.objects.filter(model_config_id=config.id).exists()


def test_duplicate_model_is_rejected():
    operator = _user("catalog-operator-4", operator=True)
    _config("duplicate-catalog")
    payload = {
        "provider": "deepseek",
        "api_protocol": "deepseek",
        "api_key_env": "DEEPSEEK_API_KEY",
        "model_name": "duplicate-catalog",
        "base_url": "https://api.example.test",
    }

    response = _call(
        operator,
        "post",
        "/api/model-configs/",
        payload,
        view=ModelConfigViewSet.as_view({"post": "create"}),
    )

    assert response.status_code == 400
    assert AIModelConfig.objects.filter(model_name="duplicate-catalog").count() == 1


def test_assistant_rejects_unknown_model():
    author = _user("catalog-author-unknown", superuser=True)

    response = _call(
        author,
        "post",
        "/api/ai/assistants/",
        {
            "display_name": "无模型",
            "model_config_id": 999999,
            "system_prompt": "",
            "agent_kind": "executor",
            "tools": [],
        },
        view=AssistantViewSet.as_view({"post": "create"}),
    )

    assert response.status_code == 400
    assert AIAssistant.objects.count() == 0


def test_author_with_empty_grant_sees_no_models_and_cannot_select():
    author = _user("catalog-author")
    assistant_api.grant_assistant_author(author.id)
    config = _config("author-hidden")

    response = _call(
        author,
        "get",
        "/api/ai/model-options/",
        view=ModelOptionsView.as_view(),
        query="?model_kind=chat",
    )

    assert response.status_code == 200
    assert response.data["models"] == []
    assert assistant_api.can_select_model(author.id, config.id) is False


def test_discover_returns_models_without_secret(monkeypatch):
    operator = _user("catalog-discover", operator=True)
    monkeypatch.setattr(
        "backend.apps.model_config.views.api.discover_model_names",
        lambda *args, **kwargs: {"models": ["deepseek-chat"], "source": "test", "reason": ""},
    )
    payload = {
        "provider": "deepseek",
        "api_protocol": "deepseek",
        "api_key_env": "DEEPSEEK_API_KEY",
        "base_url": "https://api.deepseek.com",
    }

    response = _call(
        operator,
        "post",
        "/api/model-configs/discover/",
        payload,
        view=ModelConfigDiscoverView.as_view(),
    )

    assert response.status_code == 200
    assert response.data["models"] == ["deepseek-chat"]


def test_old_ai_model_config_route_is_gone():
    with pytest.raises(Resolver404):
        resolve("/api/ai/model-configs/")


def test_superuser_model_options_do_not_need_grant_rows():
    root = _user("catalog-root", superuser=True)
    _config("root-visible")

    response = _call(
        root,
        "get",
        "/api/ai/model-options/",
        view=ModelOptionsView.as_view(),
        query="?model_kind=chat",
    )

    assert response.status_code == 200
    names = [row["model_name"] for row in response.data["models"]]
    assert "root-visible" in names


def test_plain_user_without_author_grant_cannot_read_options():
    plain = _user("catalog-plain-options")
    _config("plain-visible")

    response = _call(
        plain,
        "get",
        "/api/ai/model-options/",
        view=ModelOptionsView.as_view(),
        query="?model_kind=chat",
    )

    assert response.status_code == 403
