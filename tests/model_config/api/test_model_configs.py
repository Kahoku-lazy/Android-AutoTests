from __future__ import annotations

import importlib

from datetime import timedelta

import pytest

from django.apps import apps as django_apps
from django.contrib.auth import get_user_model
from django.core.exceptions import FieldDoesNotExist
from django.db import IntegrityError, models
from django.urls import Resolver404, resolve
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.model_config import api as model_config_api
from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.model_config.views import (
    ModelConfigViewSet,
    ModelCredentialOptionsView,
    ModelQuickCreateView,
    ModelQuickUpdateView,
)

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_PATH = "/api/model-configs/"


def _admin() -> get_user_model:
    return get_user_model().objects.create_user(
        username="model-config-admin", password="pass", is_superuser=True, is_staff=True
    )


def _request(user, method: str, path: str, data=None, *, query=""):
    factory = APIRequestFactory()
    request = getattr(factory, method)(path + query, data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return request


def _config(source_name: str = "TESTLLM", name: str = "deepseek-flash", **overrides):
    source = AIModelSource.objects.get(name=source_name)
    return AIModelConfig.objects.create(
        provider="openai" if source_name == "TESTLLM" else source.credential_type.split("_")[0],
        source=source,
        model_name=name,
        **overrides,
    )


def test_model_config_source_is_real_fk_without_redundant_connection_columns():
    field = AIModelConfig._meta.get_field("source")
    assert isinstance(field, models.ForeignKey)
    assert field.remote_field.on_delete is models.PROTECT
    assert field.remote_field.related_name == "configs"
    for name in ("api_key_env", "base_url"):
        with pytest.raises(FieldDoesNotExist):
            AIModelConfig._meta.get_field(name)

    config = _config()
    with pytest.raises(models.deletion.ProtectedError):
        config.source.delete()
    assert AIModelConfig.objects.filter(pk=config.pk).exists()

    other = _config(name=config.model_name, source_name="DEEPSEEK")
    with pytest.raises(IntegrityError):
        AIModelConfig.objects.create(
            provider="deepseek",
            source=other.source,
            model_name=other.model_name,
        )


def test_model_dto_derives_connection_from_source_and_reflects_changes_immediately():
    config = _config()
    original = model_config_api.get_model_config(config.id)
    assert original.source == "TESTLLM"
    assert original.api_key_env == "OPENAI_API_KEY"
    assert original.base_url == "https://test-llm.lanjingerp.com/v1"
    assert original.credential_type == "openai_credential"
    assert original.connection == {"base_url": "https://test-llm.lanjingerp.com/v1"}

    source = config.source
    source.api_key_env = "COMPLETELY_RANDOM_KEY_REF"
    source.connection = {"base_url": "https://changed.example.test/v2"}
    source.save(update_fields=["api_key_env", "connection"])

    changed = model_config_api.get_model_config(config.id)
    assert changed.api_key_env == "COMPLETELY_RANDOM_KEY_REF"
    assert changed.base_url == "https://changed.example.test/v2"
    assert changed.connection == {"base_url": "https://changed.example.test/v2"}
    assert model_config_api.find_by_api_key_env("COMPLETELY_RANDOM_KEY_REF").id == config.id
    runtime = changed.runtime_spec()
    assert runtime["model_config_id"] == config.id
    assert runtime["billing_provider"] == "openai"
    assert runtime["api_key_env"] == "COMPLETELY_RANDOM_KEY_REF"


def test_billing_provider_ignores_display_provider_and_key_label():
    config = _config()
    AIModelConfig.objects.filter(pk=config.pk).update(provider="公司网关")
    config.source.api_key_env = "DEEPSEEK_API_KEY#misleading"
    config.source.save(update_fields=["api_key_env"])

    dto = model_config_api.get_model_config(config.id)
    assert dto.provider == "公司网关"
    assert dto.billing_provider == "openai"
    assert dto.runtime_spec()["billing_provider"] == "openai"

    with pytest.raises(ValueError):
        model_config_api.quick_update_model_config(
            config.id, {"provider": "bad name", "model_name": config.model_name}
        )


def test_credentials_catalog_only_exposes_chat_and_embedding_kinds():
    admin = _admin()
    response = ModelCredentialOptionsView.as_view()(_request(admin, "get", f"{_PATH}credentials/"))
    assert response.status_code == 200
    options = {item["type"]: item for item in response.data["credentials"]}
    assert "openai_credential" in options
    assert options["openai_credential"]["api_key_required"] is True
    assert any(field["name"] == "base_url" for field in options["openai_credential"]["fields"])
    assert set(options["dashscope_credential"]["kinds"]) == {"chat", "embedding"}
    all_kinds = {kind for item in options.values() for kind in item["kinds"]}
    assert all_kinds == {"chat", "embedding"}


def test_old_model_write_routes_return_404_and_data_unchanged():
    admin = _admin()
    config = _config()
    factory = APIRequestFactory()

    post_request = factory.post(
        _PATH, {"source": "DEEPSEEK", "model_name": "legacy"}, format="json"
    )
    post_request.user_id = str(admin.id)
    force_authenticate(post_request, user=admin)
    post_response = ModelConfigViewSet.as_view({"post": "removed_collection"})(post_request)
    assert post_response.status_code == 404

    patch_request = factory.patch(f"{_PATH}{config.id}/", {"provider": "deepseek"}, format="json")
    patch_request.user_id = str(admin.id)
    force_authenticate(patch_request, user=admin)
    patch_response = ModelConfigViewSet.as_view({"patch": "removed_detail"})(
        patch_request, pk=config.id
    )
    assert patch_response.status_code == 404

    for path in (
        "/api/model-configs/sources/",
        "/api/model-configs/sources/1/",
        "/api/model-configs/probe-image/",
    ):
        with pytest.raises(Resolver404):
            resolve(path)
    assert AIModelConfig.objects.count() == 1
    config.refresh_from_db()
    assert config.provider == "openai"


def test_updated_at_advances_on_quick_update_and_is_read_only():
    admin = _admin()
    created_request = APIRequestFactory().post(
        f"{_PATH}quick-create/",
        {
            "credential_type": "openai_credential",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-test-1234",
            "model_kind": "chat",
            "model_names": ["gpt-4.1-mini"],
        },
        format="json",
    )
    created_request.user_id = str(admin.id)
    force_authenticate(created_request, user=admin)
    created = ModelQuickCreateView.as_view()(created_request)
    assert created.status_code == 201
    config_id = created.data["configs"][0]["id"]
    old = timezone.now() - timedelta(days=1)
    AIModelConfig.objects.filter(pk=config_id).update(updated_at=old)

    request = APIRequestFactory().patch(
        f"{_PATH}{config_id}/quick-update/",
        {"provider": "公司网关", "updated_at": "2000-01-01T00:00:00Z"},
        format="json",
    )
    request.user_id = str(admin.id)
    force_authenticate(request, user=admin)
    updated = ModelQuickUpdateView.as_view()(request, pk=config_id)
    assert updated.status_code == 200
    config = AIModelConfig.objects.get(pk=config_id)
    assert config.provider == "公司网关"
    assert config.updated_at > old
    assert parse_datetime(updated.data["updated_at"]) == config.updated_at

    list_request = _request(admin, "get", _PATH)
    listing = ModelConfigViewSet.as_view({"get": "list"})(list_request)
    assert listing.status_code == 200
    row = next(item for item in listing.data["configs"] if item["id"] == config_id)
    assert row["updated_at"] == updated.data["updated_at"]
    assert row["billing_provider"] == "openai"


def test_historical_tts_row_remains_listable_but_not_quick_updatable():
    admin = _admin()
    config = _config(source_name="DASHSCOPE", name="qwen3-tts-flash", model_kind="tts")
    before_provider = config.provider
    list_request = _request(admin, "get", _PATH)
    listing = ModelConfigViewSet.as_view({"get": "list"})(list_request)
    assert listing.status_code == 200
    assert any(
        item["id"] == config.id and item["model_kind"] == "tts" for item in listing.data["configs"]
    )

    request = APIRequestFactory().patch(
        f"{_PATH}{config.id}/quick-update/",
        {"provider": "我的语音"},
        format="json",
    )
    request.user_id = str(admin.id)
    force_authenticate(request, user=admin)
    rejected = ModelQuickUpdateView.as_view()(request, pk=config.id)
    assert rejected.status_code == 400
    config.refresh_from_db()
    assert config.model_kind == "tts"
    assert config.provider == before_provider


def test_0006_reverse_preflight_rejects_duplicate_old_unique_key():
    migration = importlib.import_module(
        "backend.apps.model_config.migrations.0006_model_config_source_fk"
    )
    first_source = AIModelSource.objects.create(
        name="preflight-fork-a",
        credential_type="openai_credential",
        api_key_env="SHARED_KEY#same",
        connection={"base_url": "https://a.example.test/v1"},
        api_key_encrypted="v1:a",
    )
    second_source = AIModelSource.objects.create(
        name="preflight-fork-b",
        credential_type="openai_credential",
        api_key_env="SHARED_KEY#same",
        connection={"base_url": "https://b.example.test/v1"},
        api_key_encrypted="v1:b",
    )
    AIModelConfig.objects.create(
        provider="openai",
        source=first_source,
        model_name="same-model",
    )
    AIModelConfig.objects.create(
        provider="openai",
        source=second_source,
        model_name="other-model",
    )
    migration._preflight_reverse(django_apps, None)

    duplicate = AIModelConfig.objects.create(
        provider="openai",
        source=second_source,
        model_name="same-model",
    )
    with pytest.raises(RuntimeError, match="旧唯一约束"):
        migration._preflight_reverse(django_apps, None)
    assert AIModelConfig.objects.filter(pk=duplicate.pk).exists()
