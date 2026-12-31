from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.test import RequestFactory

from backend.apps.case_manager import views_drf
from backend.apps.case_manager.api import create_row, get_sheet
from backend.apps.case_manager.models import LIBRARY_AUTOMATION, AutomationCase, CaseProject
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


def test_copy_row_creates_independent_row_with_steps_and_metadata():
    user = User.objects.create_user(username="sheet-copy", password="x")
    owner = str(user.id)
    project = CaseProject.objects.create(
        name="复制用例项目",
        library_kind=LIBRARY_AUTOMATION,
        created_by=owner,
    )
    source = create_row(
        project_id=project.id,
        user_id=owner,
        title="开关功能",
        priority="P0",
        system="WEB",
        business_type="lighting",
        module="开关",
        precondition="设备在线",
        steps=[
            {
                "action": "打开开关",
                "assertion": "灯亮",
                "anchor": {"page": "详情", "entry": "首页"},
                "log": {"sku": "H705F", "port": 1, "keywords": ["ok", "done"]},
            }
        ],
    )

    request = _request(
        "post",
        f"/api/cases/projects/{project.id}/rows/{source['id']}/copy/",
        user,
    )
    response = views_drf.CaseProjectViewSet.as_view({"post": "copy_row"})(
        request,
        pk=str(project.id),
        case_id=source["id"],
    )

    assert response.status_code == 201
    copied = response.data
    assert copied["id"] != source["id"]
    assert copied["title"] == "开关功能 副本"
    assert copied["priority"] == "P0"
    assert copied["system"] == "WEB"
    assert copied["business_type"] == "lighting"
    assert copied["module"] == "开关"
    assert copied["precondition"] == "设备在线"
    assert copied["steps"][0]["action"] == "打开开关"
    assert copied["steps"][0]["assertion"] == "灯亮"
    assert copied["steps"][0]["anchor"] == {"page": "详情", "entry": "首页"}
    assert copied["steps"][0]["log"] == {"sku": "H705F", "port": 1, "keywords": ["ok", "done"]}
    assert copied["steps"][0]["id"] != source["steps"][0]["id"]

    copy_obj = AutomationCase.objects.get(id=copied["id"])
    source_obj = AutomationCase.objects.get(id=source["id"])
    assert copy_obj.project_id == project.id
    assert copy_obj.created_by == owner
    assert copy_obj.updated_by == owner
    assert copy_obj.sort_order == 1
    assert copy_obj.source_case_id == ""
    assert copy_obj.source_task_id == ""
    assert source_obj.title == "开关功能"
    assert list(copy_obj.steps.values_list("sort_order", "action", "assertion")) == [
        (1, "打开开关", "灯亮")
    ]
    assert get_sheet(project_id=project.id, user_id=owner)["project"]["case_count"] == 2
