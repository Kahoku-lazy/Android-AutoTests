from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.test import RequestFactory

from backend.apps.case_manager import views_drf
from backend.shared.auth.jwt_auth import create_access_token

pytestmark = [pytest.mark.api, pytest.mark.django_db]

User = get_user_model()


def _request(method: str, path: str, user, body=None):
    factory = RequestFactory()
    raw = getattr(factory, method)(
        path,
        data=json.dumps(body or {}),
        content_type="application/json",
    )
    raw.user_id = str(user.id)
    raw.META["HTTP_AUTHORIZATION"] = f"Bearer {create_access_token(str(user.id))}"
    return raw


def test_create_requires_library_kind():
    user = User.objects.create_user(username="sheet-user", password="x")
    request = _request("post", "/api/cases/projects/", user, {"name": "回归"})
    response = views_drf.CaseProjectViewSet.as_view({"post": "create"})(request)
    assert response.status_code == 400


def test_old_directory_route_is_not_registered():
    from backend.apps.case_manager.urls import urlpatterns

    paths = [str(getattr(item, "pattern", "")) for item in urlpatterns]
    assert not any("directories" in path or "files" in path for path in paths)


def test_edit_row_ignores_reserved_body_keys(monkeypatch):
    user = User.objects.create_user(username="sheet-editor", password="x")
    captured = {}

    def fake_update_row(**kwargs):
        captured.update(kwargs)
        return {"id": kwargs["case_id"]}

    monkeypatch.setattr(views_drf.case_api, "update_row", fake_update_row)
    request = _request(
        "patch",
        "/api/cases/projects/1/rows/c1/",
        user,
        {
            "project_id": 99,
            "case_id": "evil",
            "user_id": "evil",
            "include_all": True,
            "title": "改标题",
        },
    )
    response = views_drf.CaseProjectViewSet.as_view({"patch": "edit_row"})(
        request, pk="1", case_id="c1"
    )

    assert response.status_code == 200
    assert captured["project_id"] == 1
    assert captured["case_id"] == "c1"
    assert captured["user_id"] == str(user.id)
    assert captured["include_all"] is False
    assert captured["title"] == "改标题"
