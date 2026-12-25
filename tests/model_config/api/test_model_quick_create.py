from __future__ import annotations

import asyncio
import http.client
import json
import logging

import pytest

from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.model_config import api as model_config_api
from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.model_config.services.secrets import decrypt_api_key, encrypt_api_key
from backend.apps.model_config.views import (
    ModelCatalogView,
    ModelConfigDiscoverView,
    ModelQuickCreateView,
    ModelQuickUpdateView,
)
from engines.ae_harness.env import load_secret

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_PATH = "/api/model-configs/"


def _operator(name: str = "quick-model-admin"):
    return get_user_model().objects.create_user(
        username=name, password="pass", is_superuser=True, is_staff=True
    )


def _post(view, payload, user):
    request = APIRequestFactory().post(f"{_PATH}quick-create/", payload, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return view(request)


def _discover(payload, user):
    request = APIRequestFactory().post(f"{_PATH}discover/", payload, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return ModelConfigDiscoverView.as_view()(request)


def _update(pk, payload, user):
    request = APIRequestFactory().patch(f"{_PATH}{pk}/quick-update/", payload, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return ModelQuickUpdateView.as_view()(request, pk=pk)


def _catalog(params, user):
    request = APIRequestFactory().get(f"{_PATH}catalog/", params)
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return ModelCatalogView.as_view()(request)


def _create(admin, **overrides):
    payload = {
        "credential_type": "openai_credential",
        "base_url": "https://gateway.example.test/v1",
        "api_key": "sk-quick-test-1234",
        "model_kind": "chat",
        "model_names": ["gpt-4.1-mini"],
    }
    payload.update(overrides)
    response = _post(ModelQuickCreateView.as_view(), payload, admin)
    assert response.status_code == 201, response.data
    return response


async def _read_secret_async(label: str) -> str:
    return load_secret(label)


def test_quick_create_chat_models_encrypts_key_and_resolves_runtime_secret():
    admin = _operator()
    fake_key = "sk-quick-test-12345678"
    response = _create(
        admin,
        api_key=fake_key,
        model_names=["gpt-4.1-mini", "custom-chat-model"],
        input_types=["text/plain", "image/*"],
    )

    assert fake_key not in str(response.data)
    source = AIModelSource.objects.get(name__startswith="quick-")
    assert source.credential_type == "openai_credential"
    assert source.connection == {"base_url": "https://gateway.example.test/v1"}
    assert source.api_key_encrypted
    assert fake_key not in source.api_key_encrypted
    assert source.api_key_hint == "5678"
    configs = list(AIModelConfig.objects.filter(source=source).order_by("model_name"))
    assert [item.model_name for item in configs] == sorted(["gpt-4.1-mini", "custom-chat-model"])
    assert all(item.model_kind == "chat" for item in configs)
    assert all(item.provider == "openai" for item in configs)
    assert all(item.source_id == source.id for item in configs)
    assert all(item.model_class == "openai_chat" for item in configs)
    assert all(item.input_types == ["text/plain", "image/*"] for item in configs)
    assert load_secret(source.api_key_env) == fake_key
    assert source.api_key_env not in fake_key

    from backend.apps.model_config import api as model_api

    runtime = model_api.get_model_config(configs[0].id).runtime_spec()
    assert fake_key not in str(runtime)
    assert runtime["api_key_env"] == source.api_key_env
    assert runtime["base_url"] == "https://gateway.example.test/v1"
    assert runtime["model_config_id"] == configs[0].id
    assert runtime["billing_provider"] == "openai"
    response_row = next(row for row in response.data["configs"] if row["id"] == configs[0].id)
    assert response_row["source"] == source.name
    assert response_row["api_key_env"] == source.api_key_env
    assert response_row["base_url"] == "https://gateway.example.test/v1"
    assert response_row["billing_provider"] == "openai"


def test_quick_create_input_types_default_to_text_and_reject_empty_list():
    admin = _operator()
    _create(admin, model_names=["gpt-4.1-mini"])
    assert AIModelConfig.objects.get().input_types == ["text/plain"]

    rejected = _post(
        ModelQuickCreateView.as_view(),
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-input-types-empty-1234",
            "model_kind": "chat",
            "model_names": ["gpt-4o-mini"],
            "input_types": [],
        },
        admin,
    )
    assert rejected.status_code == 400
    assert "至少选择一种" in str(rejected.data)
    assert AIModelSource.objects.filter(name__startswith="quick-").count() == 1
    assert AIModelConfig.objects.count() == 1


def test_quick_create_chat_persists_per_model_image_support():
    admin = _operator()
    response = _create(
        admin,
        model_names=["gpt-4.1-mini", "qwen-plus"],
        model_input_types={
            "gpt-4.1-mini": ["text/plain"],
            "qwen-plus": ["text/plain", "image/*"],
        },
    )
    configs = {item.model_name: item for item in AIModelConfig.objects.all()}
    assert configs["gpt-4.1-mini"].input_types == ["text/plain"]
    assert configs["qwen-plus"].input_types == ["text/plain", "image/*"]
    rows = {row["model_name"]: row for row in response.data["configs"]}
    assert rows["gpt-4.1-mini"]["input_types"] == ["text/plain"]
    assert rows["qwen-plus"]["input_types"] == ["text/plain", "image/*"]

    missing = _post(
        ModelQuickCreateView.as_view(),
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-quick-test-1234",
            "model_kind": "chat",
            "model_names": ["gpt-4o-mini"],
            "model_input_types": {},
        },
        admin,
    )
    assert missing.status_code == 400
    unknown = _post(
        ModelQuickCreateView.as_view(),
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-quick-test-1234",
            "model_kind": "chat",
            "model_names": ["gpt-4o-mini"],
            "model_input_types": {"not-selected": ["text/plain"]},
        },
        admin,
    )
    assert unknown.status_code == 400
    assert AIModelConfig.objects.count() == 2
    assert AIModelSource.objects.filter(name__startswith="quick-").count() == 1


def test_quick_create_validates_kind_key_protocol_and_embedding_dimensions():
    admin = _operator()
    view = ModelQuickCreateView.as_view()
    missing_dimensions = _post(
        view,
        {
            "credential_type": "dashscope_credential",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "sk-embedding-test-1234",
            "model_kind": "embedding",
            "model_names": ["text-embedding-v4"],
        },
        admin,
    )
    assert missing_dimensions.status_code == 400
    assert "向量维度" in str(missing_dimensions.data)

    missing_key = _post(
        view,
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "model_kind": "chat",
            "model_names": ["gpt-4.1-mini"],
        },
        admin,
    )
    assert missing_key.status_code == 400
    assert "API Key" in str(missing_key.data)

    disallowed_kind = _post(
        view,
        {
            "credential_type": "dashscope_credential",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "sk-dashscope-test-1234",
            "model_kind": "tts",
            "model_names": ["qwen3-tts-flash"],
        },
        admin,
    )
    assert disallowed_kind.status_code == 400

    disallowed_protocol = _post(
        view,
        {
            "credential_type": "anthropic_credential",
            "base_url": "https://api.anthropic.com",
            "api_key": "sk-anthropic-test-1234",
            "model_kind": "chat",
            "model_names": ["claude-sonnet-4-6"],
        },
        admin,
    )
    assert disallowed_protocol.status_code == 400
    assert "DeepSeek、DashScope 与 OpenAI 兼容" in str(disallowed_protocol.data)

    unsupported_kind = _post(
        view,
        {
            "credential_type": "deepseek_credential",
            "base_url": "https://api.deepseek.com",
            "api_key": "sk-deepseek-test-1234",
            "model_kind": "embedding",
            "model_names": ["text-embedding-v4"],
            "dimensions": 1024,
        },
        admin,
    )
    assert unsupported_kind.status_code == 400
    assert AIModelSource.objects.filter(name__startswith="quick-").count() == 0

    created = _post(
        view,
        {
            "credential_type": "dashscope_credential",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "sk-embedding-test-1234",
            "model_kind": "embedding",
            "model_names": ["text-embedding-v4"],
            "dimensions": 1024,
        },
        admin,
    )
    assert created.status_code == 201
    config = AIModelConfig.objects.get()
    assert config.model_kind == "embedding"
    assert config.dimensions == 1024
    assert config.model_class == ""
    assert config.source_id is not None


def test_discover_preview_uses_user_credentials_filters_kind_and_returns_dimensions(monkeypatch):
    admin = _operator()
    fake_key = "sk-discover-test-1234"
    calls = []

    def fake_discover(api_key_env, base_url="", *, api_key=None):
        calls.append((api_key_env, base_url, api_key))
        return {
            "models": ["text-embedding-v4", "gpt-4o", "custom-embedding-model"],
            "source": "remote",
            "reason": "",
        }

    monkeypatch.setattr(
        "backend.apps.model_config.services.discover.discover_models", fake_discover
    )
    response = _discover(
        {
            "credential_type": "dashscope_credential",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": fake_key,
            "model_kind": "embedding",
        },
        admin,
    )

    assert response.status_code == 200
    assert calls == [("", "https://dashscope.aliyuncs.com/compatible-mode/v1", fake_key)]
    assert response.data["models"] == ["text-embedding-v4", "custom-embedding-model"]
    assert fake_key not in str(response.data)
    item = next(entry for entry in response.data["items"] if entry["name"] == "text-embedding-v4")
    assert item["dimensions"] == 1024

    assert _discover({"source": "TESTLLM"}, admin).status_code == 400
    assert (
        _discover(
            {
                "credential_type": "deepseek_credential",
                "base_url": "https://api.deepseek.com",
                "api_key": fake_key,
                "model_kind": "embedding",
            },
            admin,
        ).status_code
        == 400
    )
    assert (
        _discover(
            {
                "credential_type": "dashscope_credential",
                "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
                "api_key": fake_key,
                "model_kind": "tts",
            },
            admin,
        ).status_code
        == 400
    )


def test_quick_create_and_discover_preview_reject_non_operator():
    plain = get_user_model().objects.create_user(username="quick-model-plain", password="pass")
    payload = {
        "credential_type": "openai_credential",
        "base_url": "https://gateway.example.test/v1",
        "api_key": "sk-quick-test-1234",
        "model_kind": "chat",
        "model_names": ["gpt-4.1-mini"],
    }
    assert _post(ModelQuickCreateView.as_view(), payload, plain).status_code == 403
    assert (
        _discover(
            {
                "credential_type": "openai_credential",
                "base_url": "https://gateway.example.test/v1",
                "api_key": "sk-quick-test-1234",
                "model_kind": "chat",
            },
            plain,
        ).status_code
        == 403
    )
    assert AIModelSource.objects.filter(name__startswith="quick-").count() == 0


def test_quick_create_saves_custom_provider():
    admin = _operator()
    response = _create(
        admin,
        api_key="sk-provider-test-1234",
        provider="公司网关",
    )

    config = AIModelConfig.objects.get(model_name="gpt-4.1-mini")
    assert config.provider == "公司网关"
    assert config.model_class == "openai_chat"
    assert "parameters" not in response.data["configs"][0]
    assert response.data["configs"][0]["provider"] == "公司网关"
    assert config.source.api_key_env.startswith("OPENAI_API_KEY#")
    assert response.data["configs"][0]["billing_provider"] == "openai"

    for provider, expected in (("bad name", 400), ("a" * 33, 400), ("bad#name", 400)):
        rejected = _post(
            ModelQuickCreateView.as_view(),
            {
                "credential_type": "openai_credential",
                "base_url": "https://gateway.example.test/v1",
                "api_key": "sk-provider-test-1234",
                "provider": provider,
                "model_kind": "chat",
                "model_names": ["gpt-4.1-mini"],
            },
            admin,
        )
        assert rejected.status_code == expected
        assert AIModelSource.objects.filter(name__startswith="quick-").count() == 1


def test_catalog_only_returns_default_implementation_and_rejects_bad_requests():
    admin = _operator()
    response = _catalog({"credential_type": "openai_credential", "model_kind": "chat"}, admin)
    assert response.status_code == 200
    classes = response.data["model_classes"]
    assert [item["model_class"] for item in classes] == ["openai_chat"]
    chat = classes[0]
    assert "temperature" in chat["default_parameter_schema"]["properties"]
    card = next(item for item in chat["models"] if item["name"] == "gpt-4.1-mini")
    assert "parameter_schema" in card

    embedding = _catalog(
        {"credential_type": "dashscope_credential", "model_kind": "embedding"}, admin
    )
    assert embedding.status_code == 200
    assert len(embedding.data["model_classes"]) == 1
    assert embedding.data["model_classes"][0]["model_class"] == ""

    plain = get_user_model().objects.create_user(username="quick-catalog-plain", password="pass")
    assert (
        _catalog({"credential_type": "openai_credential", "model_kind": "chat"}, plain).status_code
        == 403
    )
    assert _catalog({"model_kind": "chat"}, admin).status_code == 400
    assert _catalog({"source": "TESTLLM", "model_kind": "chat"}, admin).status_code == 400
    assert (
        _catalog(
            {"credential_type": "deepseek_credential", "model_kind": "embedding"}, admin
        ).status_code
        == 400
    )
    assert (
        _catalog({"credential_type": "not_a_credential", "model_kind": "chat"}, admin).status_code
        == 400
    )


def test_quick_update_changes_provider_key_and_input_types():
    admin = _operator()
    created = _create(
        admin,
        api_key="sk-old-secret-1234",
        provider="openai",
    )
    config_id = created.data["configs"][0]["id"]
    config = AIModelConfig.objects.get(pk=config_id)
    original_source_id = config.source_id
    new_key = "sk-new-secret-5678"

    updated = _update(
        config_id,
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v2",
            "api_key": new_key,
            "provider": "公司网关",
            "model_kind": "chat",
            "model_name": "gpt-4o-mini",
            "input_types": ["text/plain", "image/*"],
        },
        admin,
    )

    assert updated.status_code == 200
    assert new_key not in str(updated.data)
    config.refresh_from_db()
    assert config.provider == "公司网关"
    assert config.model_name == "gpt-4o-mini"
    assert config.model_class == "openai_chat"
    assert config.input_types == ["text/plain", "image/*"]
    assert config.source_id == original_source_id
    assert config.source.connection["base_url"] == "https://gateway.example.test/v2"
    assert load_secret(config.source.api_key_env) == new_key
    assert updated.data["billing_provider"] == "openai"
    assert updated.data["base_url"] == "https://gateway.example.test/v2"

    keep_key = _update(
        config_id,
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v2",
            "api_key": "",
            "provider": "公司网关",
            "model_kind": "chat",
            "model_name": "gpt-4o-mini",
            "input_types": ["text/plain"],
        },
        admin,
    )
    assert keep_key.status_code == 200
    config.refresh_from_db()
    assert load_secret(config.source.api_key_env) == new_key
    assert config.input_types == ["text/plain"]

    empty_inputs = _update(config_id, {"input_types": []}, admin)
    assert empty_inputs.status_code == 400
    config.refresh_from_db()
    assert config.input_types == ["text/plain"]


def test_quick_update_forks_shared_source_and_keeps_sibling_model_intact():
    admin = _operator()
    created = _create(
        admin,
        api_key="sk-shared-old-1234",
        model_names=["gpt-4.1-mini", "gpt-4o-mini"],
    )
    first_id, second_id = [item["id"] for item in created.data["configs"]]
    first = AIModelConfig.objects.get(pk=first_id)
    second = AIModelConfig.objects.get(pk=second_id)
    old_source_id = first.source_id
    old_env = first.source.api_key_env

    response = _update(
        first_id,
        {
            "credential_type": "openai_credential",
            "base_url": "https://fork.example.test/v1",
            "api_key": "sk-fork-secret-5678",
            "provider": "openai",
            "model_kind": "chat",
            "model_name": "gpt-4.1-mini",
        },
        admin,
    )

    assert response.status_code == 200
    first.refresh_from_db()
    second.refresh_from_db()
    assert first.source_id != old_source_id
    assert first.source.name.startswith("quick-")
    assert first.source.connection["base_url"] == "https://fork.example.test/v1"
    assert first.source.api_key_env != old_env
    assert load_secret(first.source.api_key_env) == "sk-fork-secret-5678"
    assert second.source_id == old_source_id
    assert second.source.connection["base_url"] == "https://gateway.example.test/v1"
    assert second.source.api_key_env == old_env
    assert load_secret(second.source.api_key_env) == "sk-shared-old-1234"
    assert load_secret(AIModelSource.objects.get(pk=old_source_id).api_key_env) == (
        "sk-shared-old-1234"
    )


def test_quick_update_locks_kind_preserves_non_default_class_and_validates():
    admin = _operator()
    created = _create(
        admin,
        api_key="sk-kind-test-1234",
        model_name="gpt-4.1-mini",
    )
    config_id = created.data["configs"][0]["id"]
    config = AIModelConfig.objects.get(pk=config_id)
    AIModelConfig.objects.filter(pk=config.pk).update(model_class="openai_response")

    same_protocol = _update(
        config_id,
        {
            "credential_type": "openai_credential",
            "provider": "公司网关",
            "model_kind": "chat",
            "model_name": "gpt-4.1-mini",
        },
        admin,
    )
    assert same_protocol.status_code == 200
    config.refresh_from_db()
    assert config.model_class == "openai_response"
    assert config.provider == "公司网关"

    changed_protocol = _update(
        config_id,
        {
            "credential_type": "dashscope_credential",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "sk-switch-protocol-1234",
            "model_kind": "chat",
            "model_name": "qwen-plus",
        },
        admin,
    )
    assert changed_protocol.status_code == 200
    assert changed_protocol.data["billing_provider"] == "dashscope"
    config.refresh_from_db()
    assert config.model_class == "dashscope_chat"

    bad_kind = _update(config_id, {"model_kind": "embedding"}, admin)
    assert bad_kind.status_code == 400
    no_key = _update(
        config_id,
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "model_kind": "chat",
        },
        admin,
    )
    assert no_key.status_code == 400
    assert "API 密钥" in str(no_key.data)
    config.refresh_from_db()
    assert config.source.credential_type == "dashscope_credential"


def test_quick_update_embedding_dimensions_and_role():
    admin = _operator()
    created = _create(
        admin,
        credential_type="dashscope_credential",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key="sk-embedding-test-1234",
        model_kind="embedding",
        model_names=["text-embedding-v4"],
        dimensions=1024,
    )
    config_id = created.data["configs"][0]["id"]
    missing_dimensions = _update(config_id, {"dimensions": None, "model_kind": "embedding"}, admin)
    assert missing_dimensions.status_code == 400
    assert "向量维度" in str(missing_dimensions.data)

    plain = get_user_model().objects.create_user(username="quick-update-plain", password="pass")
    denied = _update(config_id, {"provider": "my-gateway"}, plain)
    assert denied.status_code == 403
    config = AIModelConfig.objects.get(pk=config_id)
    assert config.dimensions == 1024


@pytest.mark.django_db(transaction=True)
def test_quick_created_secret_resolves_inside_running_event_loop():
    admin = _operator("quick-async-secret-admin")
    fake_key = "sk-quick-async-12345678"
    _create(admin, api_key=fake_key, model_names=["gpt-4.1-mini"])
    source = AIModelSource.objects.get(name__startswith="quick-")

    assert asyncio.run(_read_secret_async(source.api_key_env)) == fake_key


def test_catalog_supports_preserved_non_default_model_class():
    admin = _operator("quick-catalog-model-class-admin")
    response = _catalog(
        {
            "credential_type": "openai_credential",
            "model_kind": "chat",
            "model_class": "openai_response",
        },
        admin,
    )
    assert response.status_code == 200
    classes = response.data["model_classes"]
    assert [item["model_class"] for item in classes] == ["openai_response"]
    assert "default_parameter_schema" in classes[0]

    missing = _catalog(
        {
            "credential_type": "openai_credential",
            "model_kind": "chat",
            "model_class": "not-a-real-model-class",
        },
        admin,
    )
    assert missing.status_code == 400


def test_quick_update_legacy_empty_address_allows_unrelated_partial_update():
    admin = _operator("quick-empty-address-admin")
    created = _create(admin)
    config_id = created.data["configs"][0]["id"]
    config = AIModelConfig.objects.get(pk=config_id)
    source = config.source
    source.connection = {}
    source.save(update_fields=["connection"])

    response = _update(config_id, {"provider": "自定义网关", "base_url": ""}, admin)
    assert response.status_code == 200, response.data
    config.refresh_from_db()
    assert config.provider == "自定义网关"
    source.refresh_from_db()
    assert source.connection == {}

    bad_address = _update(config_id, {"base_url": "ftp://bad.example.test"}, admin)
    assert bad_address.status_code == 400
    switched = _update(
        config_id,
        {"credential_type": "dashscope_credential", "base_url": ""},
        admin,
    )
    assert switched.status_code == 400
    config.refresh_from_db()
    assert config.provider == "自定义网关"


def test_quick_update_resets_context_size_when_model_identity_changes():
    admin = _operator("quick-context-size-admin")
    created = _create(admin)
    config = AIModelConfig.objects.get(pk=created.data["configs"][0]["id"])
    initial = config.context_size
    assert initial and initial > 0

    same_model = _update(
        config.id,
        {"provider": "第二网关", "base_url": "https://gateway.example.test/v1"},
        admin,
    )
    assert same_model.status_code == 200
    assert same_model.data["context_size"] == initial

    changed = _update(
        config.id,
        {
            "model_name": "manual-unknown-model",
            "base_url": "https://gateway.example.test/v1",
        },
        admin,
    )
    assert changed.status_code == 200, changed.data
    assert changed.data["context_size"] is None
    config.refresh_from_db()
    assert config.context_size is None


def test_delete_last_quick_config_removes_generated_source():
    admin = _operator("quick-delete-source-admin")
    created = _create(admin)
    config = AIModelConfig.objects.get(pk=created.data["configs"][0]["id"])
    source_id = config.source_id

    model_config_api.delete_model_config(config.id)

    assert not AIModelConfig.objects.filter(pk=config.id).exists()
    assert not AIModelSource.objects.filter(pk=source_id).exists()


def test_delete_shared_quick_config_keeps_source_until_last_reference():
    admin = _operator("quick-delete-shared-admin")
    _create(admin, model_names=["gpt-4.1-mini", "custom-chat-model"])
    configs = list(AIModelConfig.objects.order_by("model_name"))
    source_id = configs[0].source_id

    model_config_api.delete_model_config(configs[0].id)
    assert AIModelSource.objects.filter(pk=source_id).exists()
    assert AIModelConfig.objects.filter(pk=configs[1].id).exists()

    model_config_api.delete_model_config(configs[1].id)
    assert not AIModelSource.objects.filter(pk=source_id).exists()


def test_delete_env_only_config_keeps_historical_source():
    source = AIModelSource.objects.create(
        name="env-only-delete-test",
        credential_type="deepseek_credential",
        api_key_env="DEEPSEEK_API_KEY",
        connection={"base_url": "https://api.deepseek.com"},
        kinds=["chat"],
    )
    config = AIModelConfig.objects.create(
        provider="deepseek",
        source=source,
        model_kind="chat",
        model_name="env-only-delete-model",
    )

    model_config_api.delete_model_config(config.id)

    assert not AIModelConfig.objects.filter(pk=config.id).exists()
    assert AIModelSource.objects.filter(pk=source.id).exists()


def test_api_key_decryption_supports_secret_key_fallbacks():
    with override_settings(SECRET_KEY="old-secret-key", SECRET_KEY_FALLBACKS=[]):
        token = encrypt_api_key("sk-rotation-12345678")
    with override_settings(
        SECRET_KEY="new-secret-key",
        SECRET_KEY_FALLBACKS=["old-secret-key"],
    ):
        assert decrypt_api_key(token) == "sk-rotation-12345678"


def test_api_key_decryption_failure_logs_without_token(caplog):
    token = "v1:not-a-valid-token"
    with caplog.at_level(logging.WARNING, logger="backend.apps.model_config.services.secrets"):
        assert decrypt_api_key(token) == ""
    assert any("decryption failed" in record.message for record in caplog.records)
    assert "not-a-valid-token" not in caplog.text


class _FakeDiscoveryResponse:
    def __init__(self, payload):
        self._body = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return self._body


class _FakeDiscoveryOpener:
    def __init__(self, *, payload=None, error=None):
        self._payload = payload
        self._error = error

    def open(self, request, timeout=None):
        if self._error is not None:
            raise self._error
        return _FakeDiscoveryResponse(self._payload)


def test_discover_bridge_skips_malformed_items_and_degrades_bad_shapes(monkeypatch):
    from engines.backend_bridge.models import discover as discover_bridge

    def install(payload):
        monkeypatch.setattr(
            discover_bridge.urllib.request,
            "build_opener",
            lambda *handlers: _FakeDiscoveryOpener(payload=payload),
        )

    install({"data": [None, "m1", {"id": "m2"}]})
    mixed = discover_bridge.discover_models("", "https://models.example.test/v1", api_key="sk-test")
    assert mixed["models"] == ["m2"]
    assert mixed["source"] == "remote"

    for payload in ({"data": "m1"}, {"data": {"m1": {}}}):
        install(payload)
        result = discover_bridge.discover_models(
            "", "https://models.example.test/v1", api_key="sk-test"
        )
        assert result["models"] == []
        assert result["source"] == "manual"
        assert result["reason"]


def test_discover_bridge_degrades_transport_and_header_errors(monkeypatch):
    from engines.backend_bridge.models import discover as discover_bridge

    errors = [
        TimeoutError("timeout"),
        OSError("connection dropped"),
        http.client.BadStatusLine("bad status"),
        http.client.HTTPException("bad http"),
        ValueError("invalid header value"),
    ]
    for error in errors:
        monkeypatch.setattr(
            discover_bridge.urllib.request,
            "build_opener",
            lambda *handlers, error=error: _FakeDiscoveryOpener(error=error),
        )
        result = discover_bridge.discover_models(
            "", "https://models.example.test/v1", api_key="sk-test"
        )
        assert result["models"] == []
        assert result["source"] == "manual"
        assert result["reason"]


def test_quick_create_and_update_persist_selected_formatter():
    admin = _operator("formatter-operator")
    created = _create(
        admin,
        credential_type="deepseek_credential",
        base_url="https://api.deepseek.com",
        api_key="sk-deepseek-formatter-1234",
        model_names=["deepseek-chat"],
        formatter="DeepSeekMultiAgentFormatter",
    )
    data = created.data["configs"][0]
    config = AIModelConfig.objects.get(pk=data["id"])
    assert config.formatter == "DeepSeekMultiAgentFormatter"
    assert data["formatter"] == "DeepSeekMultiAgentFormatter"
    runtime = model_config_api.get_model_config(config.id).runtime_spec()
    assert runtime["formatter"] == "DeepSeekMultiAgentFormatter"

    defaulted = _create(
        admin,
        credential_type="dashscope_credential",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key="sk-dashscope-formatter-1234",
        model_names=["qwen-plus"],
    )
    default_config = AIModelConfig.objects.get(pk=defaulted.data["configs"][0]["id"])
    assert default_config.formatter == "DashScopeMultiAgentFormatter"

    updated = _update(config.id, {"formatter": "OpenAIGatewayFormatter"}, admin)
    assert updated.status_code == 200, updated.data
    config.refresh_from_db()
    assert config.formatter == "OpenAIGatewayFormatter"
    assert updated.data["formatter"] == "OpenAIGatewayFormatter"

    preserved = _update(config.id, {"provider": "renamed-formatter-provider"}, admin)
    assert preserved.status_code == 200, preserved.data
    config.refresh_from_db()
    assert config.formatter == "OpenAIGatewayFormatter"

    changed = _update(
        config.id,
        {"credential_type": "dashscope_credential", "api_key": "sk-dashscope-switch-1234"},
        admin,
    )
    assert changed.status_code == 200, changed.data
    config.refresh_from_db()
    assert config.model_class == "dashscope_chat"
    assert config.formatter == "DashScopeMultiAgentFormatter"


def test_quick_formatter_rejects_unknown_and_embedding_values():
    admin = _operator("formatter-reject-operator")
    unknown = _post(
        ModelQuickCreateView.as_view(),
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-formatter-unknown-1234",
            "model_kind": "chat",
            "model_names": ["gpt-4.1-mini"],
            "formatter": "UnknownFormatter",
        },
        admin,
    )
    assert unknown.status_code == 400
    assert AIModelConfig.objects.count() == 0

    embedding = _post(
        ModelQuickCreateView.as_view(),
        {
            "credential_type": "dashscope_credential",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "sk-formatter-embedding-1234",
            "model_kind": "embedding",
            "model_names": ["text-embedding-v4"],
            "dimensions": 1024,
            "formatter": "DeepSeekMultiAgentFormatter",
        },
        admin,
    )
    assert embedding.status_code == 400
    assert AIModelConfig.objects.count() == 0

    created = _create(
        admin,
        api_key="sk-formatter-update-1234",
        model_names=["gpt-4.1-mini"],
    )
    config_id = created.data["configs"][0]["id"]
    rejected = _update(config_id, {"formatter": "UnknownFormatter"}, admin)
    assert rejected.status_code == 400
    assert AIModelConfig.objects.get(pk=config_id).formatter == "OpenAIGatewayFormatter"
