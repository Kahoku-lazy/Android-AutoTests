from __future__ import annotations

import pytest

from backend.apps.case_manager.api import create_row, delete_row, get_sheet, update_row
from backend.apps.case_manager.api_projects import list_projects
from backend.apps.case_manager.models import (
    LIBRARY_AUTOMATION,
    AutomationCase,
    CaseProject,
)

pytestmark = [pytest.mark.django_db, pytest.mark.integration]


def _project(name: str, owner: str) -> CaseProject:
    return CaseProject.objects.create(name=name, library_kind=LIBRARY_AUTOMATION, created_by=owner)


def test_superuser_lists_every_project_with_creator_name():
    _project("家电设备-2C", "2")
    _project("自己的项目", "1")

    visible_all = {row["name"]: row for row in list_projects(user_id="1", include_all=True)}
    visible_own = {row["name"] for row in list_projects(user_id="1")}

    assert set(visible_all) == {"家电设备-2C", "自己的项目"}
    assert visible_own == {"自己的项目"}
    assert visible_all["家电设备-2C"]["created_by_name"]
    assert visible_all["家电设备-2C"]["created_by"] == "2"


def test_superuser_writes_rows_of_other_peoples_project():
    project = _project("家电设备-2C", "2")

    created = create_row(
        project_id=project.id,
        user_id="1",
        include_all=True,
        title="开关功能测试",
        steps=[{"action": "点开关", "assertion": "灯亮"}],
    )
    updated = update_row(
        project_id=project.id,
        case_id=created["id"],
        user_id="1",
        include_all=True,
        module="开关模块",
    )

    row = AutomationCase.objects.get(id=created["id"])
    assert updated["module"] == "开关模块"
    assert row.module == "开关模块"
    assert row.created_by == "1"
    assert CaseProject.objects.get(id=project.id).created_by == "2"

    delete_row(project_id=project.id, case_id=created["id"], user_id="1", include_all=True)

    assert not AutomationCase.objects.filter(id=created["id"]).exists()
    assert CaseProject.objects.filter(id=project.id).exists()


def test_normal_user_cannot_write_other_peoples_project():
    project = _project("家电设备-2C", "2")

    with pytest.raises(LookupError):
        create_row(
            project_id=project.id,
            user_id="1",
            title="越权新增",
            steps=[{"action": "点开关", "assertion": "灯亮"}],
        )

    assert not AutomationCase.objects.filter(project=project).exists()


def test_project_sheet_reads_are_scoped_to_owner():
    project = _project("家电设备-2C", "2")
    AutomationCase.objects.create(
        id="TC-SCOPE-1", project=project, title="别人的用例", business_type="appliance"
    )

    with pytest.raises(LookupError):
        get_sheet(project_id=project.id, user_id="1")

    sheet = get_sheet(project_id=project.id, user_id="1", include_all=True)

    assert sheet["project"]["name"] == "家电设备-2C"
    assert [row["title"] for row in sheet["rows"]] == ["别人的用例"]
