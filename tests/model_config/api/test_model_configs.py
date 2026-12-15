from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.model_config.views import (
    ModelCatalogView,
    ModelConfigViewSet,
    ModelCredentialOptionsView,
    ModelSourceViewSet,
)

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_PATH = "/api/model-configs/"


@pytest.fixture
def admin(db):
    return get_user_model().objects.create_user(
        username="model-config-admin", password="pass", is_superuser=True, is_staff=True
    )


@pytest.fixture
def call(admin):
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


def _sources_call(admin, factory=None):
    factory = factory or APIRequestFactory()
    request = factory.get("/api/model-configs/sources/")
    request.user_id = str(admin.id)
    force_authenticate(request, user=admin)
    return ModelSourceViewSet.as_view({"get": "list"})(request)


def _discover(data, admin=None):
    from backend.apps.model_config.views import ModelConfigDiscoverView

    admin = admin or get_user_model().objects.get(username="model-config-admin")
    factory = APIRequestFactory()
    request = factory.post("/api/model-configs/discover/", data, format="json")
    request.user_id = str(admin.id)
    force_authenticate(request, user=admin)
    return ModelConfigDiscoverView.as_view()(request)


def _chat_payload(**overrides):
    payload = {
        "source": "TESTLLM",
        "model_kind": "chat",
        "model_name": "deepseek-flash",
    }
    payload.update(overrides)
    return payload


def _create_chat(call, **overrides):
    created = call("post", _chat_payload(**overrides))
    assert created.status_code == 201
    return created.data["id"]


def test_tts_config_uses_source_preset(call):
    response = call(
        "post",
        {
            "source": "DASHSCOPE",
            "model_kind": "tts",
            "model_name": "qwen3-tts-flash",
            "voice": "Cherry",
        },
    )

    assert response.status_code == 201
    config = AIModelConfig.objects.get(model_name="qwen3-tts-flash")
    assert config.model_kind == "tts"
    assert config.source == "DASHSCOPE"
    assert config.provider == "dashscope"
    assert config.api_key_env == "DASHSCOPE_API_KEY"
    assert config.base_url == "https://dashscope.aliyuncs.com/compatible-mode/v1"
    assert response.data["base_url"] == config.base_url


def test_chat_config_requires_source(call):
    response = call(
        "post",
        {"model_kind": "chat", "model_name": "deepseek-flash"},
    )

    assert response.status_code == 400
    assert "来源" in str(response.data)
    assert AIModelConfig.objects.count() == 0


def test_chat_config_rejects_manual_connection_fields(call):
    response = call(
        "post",
        _chat_payload(base_url="https://api.deepseek.com"),
    )

    assert response.status_code == 400
    assert "不能手工提交" in str(response.data)
    assert AIModelConfig.objects.count() == 0


def test_chat_source_derives_openai_protocol(call):
    response = call("post", _chat_payload(source="DEEPSEEK", model_name="deepseek-flash"))

    assert response.status_code == 201
    config = AIModelConfig.objects.get(model_name="deepseek-flash")
    assert config.source == "DEEPSEEK"
    assert config.provider == "deepseek"
    assert config.api_key_env == "DEEPSEEK_API_KEY"
    assert config.base_url == "https://api.deepseek.com"


def test_tts_config_can_be_saved_again_with_source(call):
    created = call(
        "post",
        {
            "source": "DASHSCOPE",
            "model_kind": "tts",
            "model_name": "qwen3-tts-flash",
            "voice": "Cherry",
        },
    )
    pk = created.data["id"]

    response = call(
        "patch",
        {"model_name": "qwen3-tts-flash-2", "voice": "Serena"},
        pk=pk,
    )

    assert response.status_code == 200
    config = AIModelConfig.objects.get(pk=pk)
    assert config.model_name == "qwen3-tts-flash-2"
    assert config.voice == "Serena"
    assert config.base_url == "https://dashscope.aliyuncs.com/compatible-mode/v1"


def test_patch_rejects_unsupported_parameter(call):
    pk = _create_chat(call, parameters={"temperature": 0.2})

    response = call("patch", {"parameters": {"top_k": 3}}, pk=pk)

    assert response.status_code == 400
    assert "top_k" in str(response.data)
    assert AIModelConfig.objects.get(pk=pk).parameters == {"temperature": 0.2}


def test_patch_source_updates_connection_fields(call):
    pk = _create_chat(call, source="TESTLLM")

    response = call("patch", {"source": "DEEPSEEK"}, pk=pk)

    assert response.status_code == 200
    config = AIModelConfig.objects.get(pk=pk)
    assert config.source == "DEEPSEEK"
    assert config.provider == "deepseek"
    assert config.api_key_env == "DEEPSEEK_API_KEY"
    assert config.base_url == "https://api.deepseek.com"


def test_patch_rejects_manual_provider(call):
    pk = _create_chat(call)

    response = call("patch", {"provider": "deepseek"}, pk=pk)

    assert response.status_code == 400
    assert AIModelConfig.objects.get(pk=pk).provider == "openai"


def test_source_kind_mismatch_is_rejected(call):
    response = call(
        "post",
        {
            "source": "DEEPSEEK",
            "model_kind": "embedding",
            "model_name": "text-embedding-v4",
            "dimensions": 1024,
        },
    )

    assert response.status_code == 400
    assert "不支持" in str(response.data)
    assert AIModelConfig.objects.count() == 0


def test_patch_kind_switch_to_chat_uses_source_base_url(call):
    created = call(
        "post",
        {
            "source": "DASHSCOPE",
            "model_kind": "embedding",
            "model_name": "text-embedding-v4",
            "dimensions": 1024,
        },
    )
    assert created.status_code == 201
    pk = created.data["id"]

    response = call("patch", {"model_kind": "chat"}, pk=pk)

    assert response.status_code == 200
    config = AIModelConfig.objects.get(pk=pk)
    assert config.model_kind == "chat"
    assert config.provider == "dashscope"
    assert config.base_url == "https://dashscope.aliyuncs.com/compatible-mode/v1"


def test_patch_embedding_dimensions_null_is_rejected(call):
    created = call(
        "post",
        {
            "source": "DASHSCOPE",
            "model_kind": "embedding",
            "model_name": "text-embedding-v4",
            "dimensions": 1024,
        },
    )
    pk = created.data["id"]

    response = call("patch", {"dimensions": None}, pk=pk)

    assert response.status_code == 400
    assert AIModelConfig.objects.get(pk=pk).dimensions == 1024


def test_source_list_returns_seeded_presets(admin):
    response = _sources_call(admin)

    assert response.status_code == 200
    sources = response.data["sources"]
    assert [item["name"] for item in sources] == ["DASHSCOPE", "DEEPSEEK", "TESTLLM"]
    assert [item["api_key_env"] for item in sources] == [
        "DASHSCOPE_API_KEY",
        "DEEPSEEK_API_KEY",
        "OPENAI_API_KEY",
    ]
    assert (
        sources[0]["connection"]["base_url"] == "https://dashscope.aliyuncs.com/compatible-mode/v1"
    )


def test_source_list_reads_database_and_rejects_non_operator():
    plain = get_user_model().objects.create_user(username="model-config-plain", password="pass")
    denied = _sources_call(plain)
    assert denied.status_code == 403

    admin = get_user_model().objects.create_user(
        username="model-config-admin-2", password="pass", is_superuser=True
    )
    source = AIModelSource.objects.get(name="TESTLLM")
    source.connection = {"base_url": "https://gateway.example.test/v1"}
    source.save(update_fields=["connection"])

    response = _sources_call(admin)

    assert response.status_code == 200
    testllm = next(item for item in response.data["sources"] if item["name"] == "TESTLLM")
    assert testllm["connection"]["base_url"] == "https://gateway.example.test/v1"


def test_discover_uses_source_and_requires_it(admin, monkeypatch):
    calls = []

    monkeypatch.setattr(
        "backend.apps.model_config.views.api.discover_model_names",
        lambda source: (
            calls.append(source) or {"models": ["deepseek-chat"], "source": "test", "reason": ""}
        ),
    )

    missing = _discover({}, admin)
    assert missing.status_code == 400

    response = _discover({"source": "TESTLLM"}, admin)

    assert response.status_code == 200
    assert response.data["models"] == ["deepseek-chat"]
    assert calls == ["TESTLLM"]


def test_credentials_and_catalog_expose_agentscope_metadata(admin):
    factory = APIRequestFactory()
    credentials_request = factory.get("/api/model-configs/credentials/")
    credentials_request.user_id = str(admin.id)
    force_authenticate(credentials_request, user=admin)
    credentials_response = ModelCredentialOptionsView.as_view()(credentials_request)

    assert credentials_response.status_code == 200
    options = {item["type"]: item for item in credentials_response.data["credentials"]}
    assert "openai_credential" in options
    assert "anthropic_credential" in options
    assert "ollama_credential" in options
    assert options["ollama_credential"]["api_key_required"] is False
    assert any(field["name"] == "base_url" for field in options["openai_credential"]["fields"])

    catalog_request = factory.get(
        "/api/model-configs/catalog/", {"source": "TESTLLM", "model_kind": "chat"}
    )
    catalog_request.user_id = str(admin.id)
    force_authenticate(catalog_request, user=admin)
    catalog_response = ModelCatalogView.as_view()(catalog_request)

    assert catalog_response.status_code == 200
    assert catalog_response.data["credential_type"] == "openai_credential"
    class_entry = catalog_response.data["model_classes"][0]
    assert class_entry["model_class"] == "openai_chat"
    assert class_entry["models"]
    assert "parameter_schema" in class_entry["models"][0]


def test_source_crud_and_model_config_follow_source_changes(admin):
    factory = APIRequestFactory()

    def _source_call(method, data=None, pk=None):
        request_url = f"/api/model-configs/sources/{pk}/" if pk else "/api/model-configs/sources/"
        request = getattr(factory, method)(request_url, data or {}, format="json")
        request.user_id = str(admin.id)
        force_authenticate(request, user=admin)
        actions = {"post": "create", "patch": "partial_update", "delete": "destroy"}
        view = ModelSourceViewSet.as_view({method: actions[method]})
        return view(request, pk=pk) if pk else view(request)

    created = _source_call(
        "post",
        {
            "name": "CUSTOM_OPENAI",
            "credential_type": "openai_credential",
            "api_key_env": "OPENAI_API_KEY",
            "connection": {"base_url": "https://custom.example.test/v1"},
        },
    )
    assert created.status_code == 201
    source_id = created.data["id"]
    assert created.data["kinds"] == ["chat", "tts", "asr", "realtime", "embedding"]

    call_view = ModelConfigViewSet.as_view({"post": "create"})
    request = factory.post(
        "/api/model-configs/",
        {
            "source": "CUSTOM_OPENAI",
            "model_kind": "chat",
            "model_name": "custom-chat",
        },
        format="json",
    )
    request.user_id = str(admin.id)
    force_authenticate(request, user=admin)
    call_create = call_view(request)
    assert call_create.status_code == 201
    config = AIModelConfig.objects.get(model_name="custom-chat")
    assert config.provider == "openai"

    updated = _source_call(
        "patch",
        {"connection": {"base_url": "https://custom2.example.test/v1"}},
        pk=source_id,
    )
    assert updated.status_code == 200
    config.refresh_from_db()
    assert config.base_url == "https://custom2.example.test/v1"

    blocked = _source_call("delete", pk=source_id)
    assert blocked.status_code == 400
    assert "模型配置" in str(blocked.data)

    AIModelConfig.objects.filter(pk=config.pk).delete()
    deleted = _source_call("delete", pk=source_id)
    assert deleted.status_code == 200
