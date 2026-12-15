from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.model_config.models import AIModelConfig
from backend.apps.model_config.views import ModelConfigViewSet

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_PATH = "/api/model-configs/"


@pytest.fixture
def call(db):
    admin = get_user_model().objects.create_user(
        username="model-config-admin", password="pass", is_superuser=True, is_staff=True
    )
    factory = APIRequestFactory()

    def _call(method, data=None, pk=None):
        request = getattr(factory, method)(_PATH, data or {}, format="json")
        request.user_id = str(admin.id)
        force_authenticate(request, user=admin)
        view = ModelConfigViewSet.as_view(
            {"get": "list", "post": "create", "patch": "partial_update", "delete": "destroy"}
        )
        return view(request, pk=pk) if pk else view(request)

    return _call


def _tts_payload(**overrides):
    payload = {
        "provider": "dashscope",
        "model_kind": "tts",
        "api_key_env": "DASHSCOPE_API_KEY",
        "base_url": "",
        "model_name": "qwen3-tts-flash",
        "voice": "Cherry",
    }
    payload.update(overrides)
    return payload


def test_tts_config_allows_blank_base_url(call):
    response = call("post", _tts_payload())

    assert response.status_code == 201
    config = AIModelConfig.objects.get(model_name="qwen3-tts-flash")
    assert config.model_kind == "tts"
    assert config.base_url == ""
    assert response.data["base_url"] == ""


def test_chat_config_still_rejects_blank_base_url(call):
    response = call(
        "post",
        {
            "provider": "deepseek",
            "model_kind": "chat",
            "api_key_env": "DEEPSEEK_API_KEY",
            "base_url": "",
            "model_name": "deepseek-flash",
        },
    )

    assert response.status_code == 400
    assert "API 地址不能为空" in str(response.data)
    assert AIModelConfig.objects.count() == 0


def test_tts_config_can_be_saved_again_without_base_url(call):
    config = AIModelConfig.objects.create(
        provider="dashscope",
        api_key_env="DASHSCOPE_API_KEY",
        model_kind="tts",
        base_url="",
        model_name="qwen3-tts-flash",
        voice="Cherry",
    )

    response = call(
        "patch",
        _tts_payload(model_name="qwen3-tts-flash-2", voice="Serena"),
        pk=config.id,
    )

    assert response.status_code == 200
    config.refresh_from_db()
    assert config.model_name == "qwen3-tts-flash-2"
    assert config.voice == "Serena"
    assert config.base_url == ""


def test_patch_rejects_unsupported_parameter(call):
    created = call(
        "post",
        {
            "provider": "deepseek",
            "model_kind": "chat",
            "api_key_env": "DEEPSEEK_API_KEY",
            "base_url": "https://api.deepseek.com",
            "model_name": "deepseek-flash",
            "parameters": {"temperature": 0.2},
        },
    )
    assert created.status_code == 201
    pk = created.data["id"]

    response = call("patch", {"parameters": {"top_k": 3}}, pk=pk)

    assert response.status_code == 400
    assert "top_k" in str(response.data)
    assert AIModelConfig.objects.get(pk=pk).parameters == {"temperature": 0.2}


def _chat_config(call, **overrides):
    payload = {
        "provider": "deepseek",
        "model_kind": "chat",
        "api_key_env": "DEEPSEEK_API_KEY",
        "base_url": "https://api.deepseek.com",
        "model_name": "deepseek-flash",
    }
    payload.update(overrides)
    created = call("post", payload)
    assert created.status_code == 201
    return created.data["id"]


def test_patch_provider_alone_must_match_existing_key(call):
    pk = _chat_config(call)

    response = call("patch", {"provider": "dashscope"}, pk=pk)

    assert response.status_code == 400
    assert AIModelConfig.objects.get(pk=pk).provider == "deepseek"


def test_patch_key_alone_must_match_existing_provider(call):
    pk = _chat_config(call)

    response = call("patch", {"api_key_env": "OPENAI_API_KEY"}, pk=pk)

    assert response.status_code == 400
    assert AIModelConfig.objects.get(pk=pk).api_key_env == "DEEPSEEK_API_KEY"


def test_patch_kind_switch_to_chat_without_base_url_is_rejected(call):
    created = call(
        "post",
        {
            "provider": "dashscope",
            "model_kind": "embedding",
            "api_key_env": "DASHSCOPE_API_KEY",
            "model_name": "text-embedding-v4",
            "dimensions": 1024,
        },
    )
    assert created.status_code == 201
    pk = created.data["id"]

    response = call("patch", {"model_kind": "chat"}, pk=pk)

    assert response.status_code == 400
    assert "API 地址" in str(response.data)
    assert AIModelConfig.objects.get(pk=pk).model_kind == "embedding"


def test_patch_kind_switch_to_chat_with_base_url_is_accepted(call):
    created = call(
        "post",
        {
            "provider": "dashscope",
            "model_kind": "embedding",
            "api_key_env": "DASHSCOPE_API_KEY",
            "model_name": "text-embedding-v4",
            "dimensions": 1024,
        },
    )
    pk = created.data["id"]

    response = call(
        "patch",
        {"model_kind": "chat", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1"},
        pk=pk,
    )

    assert response.status_code == 200
    assert AIModelConfig.objects.get(pk=pk).model_kind == "chat"


def test_patch_embedding_dimensions_null_is_rejected(call):
    created = call(
        "post",
        {
            "provider": "dashscope",
            "model_kind": "embedding",
            "api_key_env": "DASHSCOPE_API_KEY",
            "model_name": "text-embedding-v4",
            "dimensions": 1024,
        },
    )
    pk = created.data["id"]

    response = call("patch", {"dimensions": None}, pk=pk)

    assert response.status_code == 400
    assert AIModelConfig.objects.get(pk=pk).dimensions == 1024


def _discover(data):
    from backend.apps.model_config.views import ModelConfigDiscoverView

    admin = get_user_model().objects.get(username="model-config-admin")
    factory = APIRequestFactory()
    request = factory.post("/api/model-configs/discover/", data, format="json")
    request.user_id = str(admin.id)
    force_authenticate(request, user=admin)
    return ModelConfigDiscoverView.as_view()(request)


def test_discover_missing_provider_is_400(call):
    _chat_config(call)

    response = _discover({"api_key_env": "DEEPSEEK_API_KEY"})

    assert response.status_code == 400
    assert AIModelConfig.objects.count() == 1


def test_discover_missing_key_env_is_400(call):
    _chat_config(call)

    response = _discover({"provider": "deepseek"})

    assert response.status_code == 400


def test_discover_rejects_non_http_base_url(call):
    _chat_config(call)

    response = _discover(
        {
            "provider": "deepseek",
            "api_key_env": "DEEPSEEK_API_KEY",
            "base_url": "file:///tmp/models",
        }
    )

    assert response.status_code == 400
    assert "API 地址必须是" in str(response.data)
