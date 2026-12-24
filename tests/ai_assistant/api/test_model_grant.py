from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.views_drf import ModelOptionsView
from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.ops_console.views import OpsUserModelGrantView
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


def _config(name: str = "deepseek-listed") -> AIModelConfig:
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
        model_name=name,
    )


def _call(user, method: str, path: str, data=None, *, view=None, query="", **kwargs):
    factory = APIRequestFactory()
    request = getattr(factory, method)(path + query, data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return view(request, **kwargs)


def test_selectable_list_hides_models_outside_grant():
    root = _user("model-root", superuser=True)
    plain = _user("model-plain")
    own = _config("deepseek-own")
    _config("deepseek-hidden")
    from backend.apps.ai_assistant.api import grant_assistant_author, grant_model_use

    grant_assistant_author(plain.id)
    grant_model_use(plain.id, own.id)

    response = _call(
        plain,
        "get",
        "/api/ai/model-options/",
        view=ModelOptionsView.as_view(),
        query="?model_kind=chat",
    )

    assert response.status_code == 200
    names = [row["model_name"] for row in response.data["models"]]
    assert names == ["deepseek-own"]
    assert root.id != plain.id


def test_operator_can_use_model_without_grant():
    operator = _user("model-operator", operator=True)
    hidden = _config("deepseek-role")
    from backend.apps.ai_assistant.api import can_select_model, revoke_model_use

    revoke_model_use(operator.id, hidden.id)

    assert can_select_model(operator.id, hidden.id) is True


def test_operator_cannot_edit_grant_but_superuser_can():
    operator = _user("model-ops", operator=True)
    root = _user("model-root-2", superuser=True)
    target = _user("model-target")
    config = _config("deepseek-grant")
    payload = {"model_config_id": config.id, "enabled": True}

    denied = _call(
        operator,
        "post",
        f"/api/ops/users/{target.id}/model-grants/",
        payload,
        view=OpsUserModelGrantView.as_view(),
        user_id=target.id,
    )
    allowed = _call(
        root,
        "post",
        f"/api/ops/users/{target.id}/model-grants/",
        payload,
        view=OpsUserModelGrantView.as_view(),
        user_id=target.id,
    )

    assert denied.status_code == 403
    assert allowed.status_code == 200
