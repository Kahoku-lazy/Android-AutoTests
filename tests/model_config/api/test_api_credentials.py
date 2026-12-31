from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.urls import resolve
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.model_config.models import (
    AICredentialModel,
    AIModelCredential,
)
from backend.apps.model_config.services.model_listing import ModelListingError
from backend.apps.model_config.services.secrets import decrypt_api_key
from backend.apps.model_config.views import (
    ApiCredentialCreateView,
    ApiCredentialDiscoverView,
    ApiCredentialMergedListView,
    ApiCredentialModelClassificationView,
)
from engines.ae_harness.model_factory import build_model_instance

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_PATH = "/api/model-configs/api-credentials/"


def _user(name: str = "api-credential-admin", *, operator: bool = True):
    return get_user_model().objects.create_user(
        username=name,
        password="pass",
        is_superuser=operator,
        is_staff=operator,
    )


def _post(view, path: str, payload: dict, user):
    request = APIRequestFactory().post(path, payload, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return view(request)


def test_operator_loads_models_and_saves_credential_with_models(monkeypatch):
    operator = _user()
    calls: list[tuple[str, dict]] = []

    def fake_get_json(url, headers):
        calls.append((url, headers))
        return {
            "object": "list",
            "data": [
                {
                    "id": "gpt-4o",
                    "object": "model",
                    "created": 1700000000,
                    "owned_by": "openai",
                },
                {
                    "id": "text-embedding-3-large",
                    "object": "model",
                    "owned_by": "openai",
                },
                {"id": "gpt-4o", "object": "model", "owned_by": "openai"},
            ],
        }

    monkeypatch.setattr(
        "backend.apps.model_config.services.model_listing._get_json",
        fake_get_json,
    )
    secret = "sk-credential-secret-5678"
    discover_payload = {
        "api_protocol": "openai_compatible",
        "base_url": "https://gateway.example.test/v1/",
        "api_key": secret,
    }

    discovered = _post(
        ApiCredentialDiscoverView.as_view(),
        f"{_PATH}discover/",
        discover_payload,
        operator,
    )

    assert discovered.status_code == 200
    assert calls == [
        (
            "https://gateway.example.test/v1/models",
            {"Authorization": f"Bearer {secret}"},
        )
    ]
    assert discovered.data["count"] == 2
    assert [item["model_id"] for item in discovered.data["models"]] == [
        "gpt-4o",
        "text-embedding-3-large",
    ]
    assert discovered.data["models"][0]["display_name"] == ""
    assert discovered.data["models"][0]["owned_by"] == "openai"
    assert discovered.data["models"][0]["metadata"] == {
        "object": "model",
        "created": 1700000000,
    }
    assert secret not in str(discovered.data)
    assert AIModelCredential.objects.count() == 0
    assert AICredentialModel.objects.count() == 0

    tagged_models = [dict(item) for item in discovered.data["models"]]
    tagged_models[0]["model_kind"] = "chat"
    tagged_models[0]["model_class"] = "openai_chat"
    tagged_models[1]["model_kind"] = "embedding"
    tagged_models[1]["model_class"] = "openai_embedding"
    created = _post(
        ApiCredentialCreateView.as_view(),
        _PATH,
        {
            "name": "公司模型网关",
            **discover_payload,
            "models": tagged_models,
        },
        operator,
    )

    assert created.status_code == 201, created.data
    credential = AIModelCredential.objects.get()
    assert created.data["credential"]["id"] == credential.id
    assert created.data["credential"]["name"] == "公司模型网关"
    assert created.data["credential"]["api_protocol"] == "openai_compatible"
    assert created.data["credential"]["base_url"] == "https://gateway.example.test/v1"
    assert created.data["credential"]["api_key_hint"] == "5678"
    assert created.data["credential"]["has_api_key"] is True
    assert created.data["credential"]["last_fetched_at"] is not None
    assert created.data["count"] == 2
    assert secret not in str(created.data)
    assert [item["model_kind"] for item in created.data["models"]] == ["chat", "embedding"]
    assert [item["model_class"] for item in created.data["models"]] == [
        "openai_chat",
        "openai_embedding",
    ]
    assert credential.api_protocol == "openai_compatible"
    assert credential.base_url == "https://gateway.example.test/v1"
    assert credential.api_key_hint == "5678"
    assert secret not in credential.api_key_encrypted
    assert decrypt_api_key(credential.api_key_encrypted) == secret
    assert credential.last_fetched_at is not None
    assert credential.last_fetch_error == ""

    rows = list(AICredentialModel.objects.filter(credential=credential).order_by("model_id"))
    assert [row.model_id for row in rows] == ["gpt-4o", "text-embedding-3-large"]
    assert all(row.credential_id == credential.id for row in rows)
    assert all(row.fetched_at is not None for row in rows)
    by_id = {row.model_id: row for row in rows}
    assert by_id["gpt-4o"].metadata == {"object": "model", "created": 1700000000}
    assert by_id["gpt-4o"].owned_by == "openai"
    assert by_id["gpt-4o"].model_kind == "chat"
    assert by_id["gpt-4o"].model_class == "openai_chat"
    assert by_id["text-embedding-3-large"].model_kind == "embedding"
    assert by_id["text-embedding-3-large"].model_class == "openai_embedding"
    assert by_id["text-embedding-3-large"].display_name == ""
    assert resolve("/api/model-configs/api-credentials/").url_name == "api_credential_create"
    assert (
        resolve("/api/model-configs/api-credentials/discover/").url_name
        == "api_credential_discover"
    )

    credential.delete()
    assert AIModelCredential.objects.count() == 0
    assert AICredentialModel.objects.count() == 0


def test_model_listing_failure_returns_error_and_writes_nothing(monkeypatch):
    operator = _user("api-credential-failure")

    def fail_get_json(url, headers):
        raise ModelListingError("鉴权失败，请检查 API 密钥")

    monkeypatch.setattr(
        "backend.apps.model_config.services.model_listing._get_json",
        fail_get_json,
    )
    response = _post(
        ApiCredentialDiscoverView.as_view(),
        f"{_PATH}discover/",
        {
            "api_protocol": "openai_compatible",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-invalid-key-0000",
        },
        operator,
    )
    assert response.status_code == 400
    assert "鉴权失败" in str(response.data)
    assert AIModelCredential.objects.count() == 0
    assert AICredentialModel.objects.count() == 0

    invalid_url = _post(
        ApiCredentialCreateView.as_view(),
        _PATH,
        {
            "name": "非法地址",
            "api_protocol": "openai_compatible",
            "base_url": "ftp://gateway.example.test",
            "api_key": "sk-invalid-key-0000",
            "models": [],
        },
        operator,
    )
    assert invalid_url.status_code == 400
    assert AIModelCredential.objects.count() == 0
    assert AICredentialModel.objects.count() == 0


def test_non_operator_cannot_discover_or_save_api_credentials():
    plain = _user("api-credential-plain", operator=False)
    payload = {
        "name": "无权配置",
        "api_protocol": "openai_compatible",
        "base_url": "https://gateway.example.test/v1",
        "api_key": "sk-no-permission-1234",
        "models": [],
    }

    discovered = _post(
        ApiCredentialDiscoverView.as_view(),
        f"{_PATH}discover/",
        payload,
        plain,
    )
    created = _post(
        ApiCredentialCreateView.as_view(),
        _PATH,
        payload,
        plain,
    )

    assert discovered.status_code == 403
    assert created.status_code == 403
    assert AIModelCredential.objects.count() == 0
    assert AICredentialModel.objects.count() == 0


def test_model_ids_differing_only_by_case_are_both_saved():
    operator = _user("api-credential-case")
    field = AICredentialModel._meta.get_field("model_id")
    assert field.db_collation == "utf8mb4_bin"

    response = _post(
        ApiCredentialCreateView.as_view(),
        _PATH,
        {
            "name": "C2",
            "api_protocol": "openai_compatible",
            "base_url": "https://gateway.example.test/v1",
            "api_key": "sk-case-sensitive-1234",
            "models": [
                {
                    "model_id": "Qwen4-Max",
                    "display_name": "Qwen4-Max",
                    "owned_by": "",
                    "metadata": {},
                },
                {
                    "model_id": "qwen4-max",
                    "display_name": "qwen4-max",
                    "owned_by": "",
                    "metadata": {},
                },
            ],
        },
        operator,
    )

    assert response.status_code == 201, response.data
    credential = AIModelCredential.objects.get(name="C2")
    assert sorted(
        AICredentialModel.objects.filter(credential=credential).values_list("model_id", flat=True)
    ) == ["Qwen4-Max", "qwen4-max"]


def test_operator_can_edit_model_classification_tags():
    operator = _user("api-credential-tags")
    credential = AIModelCredential.objects.create(
        name="标签凭证",
        api_protocol="openai_compatible",
        base_url="https://tags.example.test/v1",
    )
    row = AICredentialModel.objects.create(credential=credential, model_id="text-embedding-v4")

    request = APIRequestFactory().patch(
        f"{_PATH}models/{row.id}/",
        {"model_kind": "embedding", "model_class": "dashscope_embedding"},
        format="json",
    )
    request.user_id = str(operator.id)
    force_authenticate(request, user=operator)
    response = ApiCredentialModelClassificationView.as_view()(request, pk=row.id)

    assert response.status_code == 200
    assert response.data["model_kind"] == "embedding"
    assert response.data["model_class"] == "dashscope_embedding"
    row.refresh_from_db()
    assert row.model_kind == "embedding"
    assert row.model_class == "dashscope_embedding"

    dimensions_request = APIRequestFactory().patch(
        f"{_PATH}models/{row.id}/",
        {"model_kind": "embedding", "dimensions": 1024},
        format="json",
    )
    dimensions_request.user_id = str(operator.id)
    force_authenticate(dimensions_request, user=operator)
    dimensions = ApiCredentialModelClassificationView.as_view()(
        dimensions_request,
        pk=row.id,
    )
    assert dimensions.status_code == 200
    assert dimensions.data["dimensions"] == 1024
    row.refresh_from_db()
    assert row.dimensions == 1024

    invalid = APIRequestFactory().patch(
        f"{_PATH}models/{row.id}/",
        {"model_kind": "x" * 33},
        format="json",
    )
    invalid.user_id = str(operator.id)
    force_authenticate(invalid, user=operator)
    rejected = ApiCredentialModelClassificationView.as_view()(invalid, pk=row.id)
    assert rejected.status_code == 400
    row.refresh_from_db()
    assert row.model_kind == "embedding"


def test_deleting_models_removes_credential_when_last_model_is_deleted():
    operator = _user("api-credential-delete")
    credential = AIModelCredential.objects.create(
        name="待删除凭证",
        api_protocol="openai_compatible",
        base_url="https://delete.example.test/v1",
    )
    first = AICredentialModel.objects.create(credential=credential, model_id="model-a")
    second = AICredentialModel.objects.create(credential=credential, model_id="model-b")
    view = ApiCredentialModelClassificationView.as_view()

    def delete(pk):
        request = APIRequestFactory().delete(f"{_PATH}models/{pk}/")
        request.user_id = str(operator.id)
        force_authenticate(request, user=operator)
        return view(request, pk=pk)

    response = delete(first.id)
    assert response.status_code == 200
    assert response.data == {
        "deleted_model_id": first.id,
        "credential_id": credential.id,
        "credential_deleted": False,
    }
    assert not AICredentialModel.objects.filter(pk=first.id).exists()
    assert AIModelCredential.objects.filter(pk=credential.id).exists()
    assert AICredentialModel.objects.filter(pk=second.id).exists()

    response = delete(second.id)
    assert response.status_code == 200
    assert response.data["credential_deleted"] is True
    assert not AICredentialModel.objects.filter(credential_id=credential.id).exists()
    assert not AIModelCredential.objects.filter(pk=credential.id).exists()

    missing = delete(second.id)
    assert missing.status_code == 404


def test_same_model_is_unique_per_credential_but_allowed_across_credentials():
    operator = _user("api-credential-merged")
    first = AIModelCredential.objects.create(
        name="凭证 A",
        api_protocol="openai_compatible",
        base_url="https://a.example.test/v1",
    )
    second = AIModelCredential.objects.create(
        name="凭证 B",
        api_protocol="openai_compatible",
        base_url="https://b.example.test/v1",
    )

    first_row = AICredentialModel.objects.create(
        credential=first,
        model_id="gpt-4o",
        model_kind="chat",
        model_class="openai_chat",
    )
    other_row = AICredentialModel.objects.create(
        credential=second,
        model_id="gpt-4o",
        model_kind="chat",
        model_class="openai_response",
    )
    assert first_row.credential_id != other_row.credential_id

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            AICredentialModel.objects.create(credential=first, model_id="gpt-4o")
    assert AICredentialModel.objects.filter(model_id="gpt-4o").count() == 2

    request = APIRequestFactory().get(f"{_PATH}merged/")
    request.user_id = str(operator.id)
    force_authenticate(request, user=operator)
    listed = ApiCredentialMergedListView.as_view()(request)
    assert listed.status_code == 200
    assert listed.data["count"] == 2
    assert [
        (
            row["credential_id"],
            row["credential_name"],
            row["model_id"],
            row["model_kind"],
            row["model_class"],
        )
        for row in listed.data["rows"]
    ] == [
        (first.id, "凭证 A", "gpt-4o", "chat", "openai_chat"),
        (second.id, "凭证 B", "gpt-4o", "chat", "openai_response"),
    ]
    assert all(row["row_key"] for row in listed.data["rows"])


def test_embedding_credential_model_builds_runtime_instance():
    from backend.apps.model_config import api as model_config_api

    credential = AIModelCredential.objects.create(
        name="Embedding",
        api_protocol="openai_compatible",
        base_url="https://embed.example.test/v1",
        api_key_encrypted="v1:unused",
    )
    row = AICredentialModel.objects.create(
        credential=credential,
        model_id="text-embedding-test",
        model_kind="embedding",
        model_class="ignored_for_embedding",
        dimensions=512,
    )

    spec = model_config_api.resolve_runtime_spec(row.id)
    assert spec["model_kind"] == "embedding"
    assert spec["credential_type"] == "openai_credential"
    assert spec["dimensions"] == 512
    assert spec["model_config_id"] == row.id
    assert spec["api_key_env"] == f"AICREDENTIAL#{credential.id}"

    built = build_model_instance(
        spec,
        environ={spec["api_key_env"]: "sk-embedding-test"},
    )
    assert built.model.model == "text-embedding-test"
    assert built.api_key_env == spec["api_key_env"]
