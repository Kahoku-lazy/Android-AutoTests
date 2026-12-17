from __future__ import annotations

import json

import pytest
import yaml

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.task_list import api
from backend.apps.task_list.models import Task
from backend.apps.task_list.views import TaskSubmitAPIView

pytestmark = [pytest.mark.django_db, pytest.mark.api]

MILESTONE = """
name: 回归
steps:
  - subject: 点一下
    description: 页面已打开
    max_attempts: 3
""".strip()


@pytest.fixture
def admin_user(db):
    return get_user_model().objects.create_user(
        username="admin", password="pass", is_superuser=True, is_staff=True
    )


def _submit(user, *, data: dict, files: dict | None = None):
    factory = APIRequestFactory()
    request = factory.post("/api/tasks/submit/", data, format="multipart")
    if files:
        request.FILES.update(files)
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return TaskSubmitAPIView.as_view()(request)


def _yaml_file(name: str = "case.yaml") -> SimpleUploadedFile:
    return SimpleUploadedFile(name, MILESTONE.encode("utf-8"), content_type="text/yaml")


@pytest.fixture
def connectable_device(monkeypatch):
    monkeypatch.setattr(
        "backend.apps.device_pool.api.list_connectable_serials", lambda: ["R5CT62RH88F"]
    )


@pytest.fixture(autouse=True)
def _workflow_and_no_dispatch(monkeypatch):
    monkeypatch.setattr(api, "dispatch_device", lambda serial: None)
    monkeypatch.setattr(
        "backend.apps.ai_assistant.api.get_sop_workflow",
        lambda workflow_id: type(
            "Workflow",
            (),
            {
                "id": workflow_id,
                "name": "回归工作流",
                "release_state": "published",
                "kind": "ui",
                "orchestration": "goal",
            },
        )(),
    )


def test_requires_workflow(admin_user, connectable_device):
    response = _submit(
        admin_user,
        data={"title": "任务", "device_serial": "R5CT62RH88F"},
        files={"config": _yaml_file()},
    )
    assert response.status_code == 400
    assert "工作流" in str(response.data)


def test_rejects_unknown_workflow(admin_user, monkeypatch, connectable_device):
    from backend.apps.ai_assistant.models import AISopWorkflow

    monkeypatch.setattr(
        "backend.apps.ai_assistant.api.get_sop_workflow",
        lambda workflow_id: (_ for _ in ()).throw(AISopWorkflow.DoesNotExist()),
    )
    response = _submit(
        admin_user,
        data={"title": "任务", "workflow_id": 99999, "device_serial": "R5CT62RH88F"},
        files={"config": _yaml_file()},
    )
    assert response.status_code == 400
    assert "工作流" in str(response.data)


def test_requires_device(admin_user):
    response = _submit(
        admin_user,
        data={"title": "任务", "workflow_id": 7},
        files={"config": _yaml_file()},
    )
    assert response.status_code == 400
    assert "设备" in str(response.data)


def test_requires_yaml(admin_user, connectable_device):
    response = _submit(
        admin_user,
        data={"title": "任务", "workflow_id": 7, "device_serial": "R5CT62RH88F"},
    )
    assert response.status_code == 400
    assert "YAML" in str(response.data)


def test_milestone_upload_does_not_store_filename_as_case_identity(admin_user, connectable_device):
    response = _submit(
        admin_user,
        data={
            "title": "任务",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_title": "乙",
        },
        files={"config": _yaml_file()},
    )
    assert response.status_code == 200
    task = Task.objects.get(id=response.data["id"])
    assert task.case_title == ""
    assert task.case_identity == {"source": "milestone", "rows": []}
    assert "case.yaml" not in str(task.case_identity)
    assert task.device_serial == "R5CT62RH88F"
    assert task.title == "任务"

    config = task.file_attachments.get(kind="config")
    assert config.filename == "case.yaml"
    assert "subject: 点一下" in config.body


def test_run_input_template_only_uses_device_serial():
    task = Task(device_serial="R5CT62RH88F")
    assert (
        api.build_sop_run_input(task)
        == "本次要操作的设备 serial 是：R5CT62RH88F。每一步的设备动作都必须带上它。"
    )


def test_platform_cases_compile_subject_from_action(admin_user, connectable_device):
    from backend.apps.case_manager.models import (
        LIBRARY_AUTOMATION,
        AutomationCase,
        AutomationStep,
        CaseProject,
    )

    project = CaseProject.objects.create(
        name="灯光项目", library_kind=LIBRARY_AUTOMATION, created_by=str(admin_user.id)
    )
    case = AutomationCase.objects.create(
        id="case-music",
        project=project,
        title="H705F 音乐功能测试（UI 验证）",
        business_type="lighting",
        created_by=str(admin_user.id),
    )
    AutomationStep.objects.create(
        case=case, sort_order=1, action="启动应用并进入详情页", assertion="停在详情页"
    )
    AutomationStep.objects.create(case=case, sort_order=2, action="删除快照", assertion="列表为空")

    response = _submit(
        admin_user,
        data={
            "title": "任务",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_source": "platform",
            "case_ids": json.dumps(["case-music"]),
        },
    )

    assert response.status_code == 200
    task = Task.objects.get(id=response.data["id"])
    steps = yaml.safe_load(task.file_attachments.get(kind="config").body)["steps"]
    assert [step["subject"] for step in steps] == ["启动应用并进入详情页", "删除快照"]
    assert all("第 " not in step["subject"] for step in steps)
    assert steps[0]["description"].startswith("用例：H705F 音乐功能测试（UI 验证）")
    assert "动作：启动应用并进入详情页" in steps[0]["description"]
    assert "断言：停在详情页" in steps[0]["description"]


def test_platform_cases_create_one_queued_task_each(admin_user, monkeypatch, connectable_device):
    from backend.apps.case_manager.models import (
        LIBRARY_AUTOMATION,
        AutomationCase,
        AutomationStep,
        CaseProject,
    )

    project = CaseProject.objects.create(
        name="灯光项目", library_kind=LIBRARY_AUTOMATION, created_by=str(admin_user.id)
    )
    cases = []
    for index, (case_id, title, action) in enumerate(
        [("case-login", "用户登录", "进入登录页"), ("case-logout", "用户登出", "点退出登录")],
        start=1,
    ):
        case = AutomationCase.objects.create(
            id=case_id,
            project=project,
            title=title,
            business_type="lighting",
            created_by=str(admin_user.id),
        )
        AutomationStep.objects.create(
            case=case, sort_order=1, action=action, assertion=f"{title}完成"
        )
        cases.append(case)

    dispatched: list[str] = []
    monkeypatch.setattr(api, "dispatch_device", lambda serial: dispatched.append(serial))

    response = _submit(
        admin_user,
        data={
            "title": "UI执行",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_source": "platform",
            "case_ids": json.dumps(["case-login", "case-logout"]),
        },
    )

    assert response.status_code == 200
    task_ids = response.data["task_ids"]
    assert len(task_ids) == 2
    assert response.data["id"] == task_ids[0]
    assert task_ids == sorted(task_ids)

    for task_id, case in zip(task_ids, cases, strict=True):
        task = Task.objects.get(id=task_id)
        assert [row["id"] for row in task.case_identity["rows"]] == [case.id]
        assert [row["title"] for row in task.case_identity["rows"]] == [case.title]
        steps = yaml.safe_load(task.file_attachments.get(kind="config").body)["steps"]
        assert [step["subject"] for step in steps] == [case.steps.first().action]

    assert dispatched == ["R5CT62RH88F"]


def test_platform_cases_reject_whole_batch_without_creating_tasks(admin_user, connectable_device):
    from backend.apps.case_manager.models import (
        LIBRARY_AUTOMATION,
        AutomationCase,
        AutomationStep,
        CaseProject,
    )

    project = CaseProject.objects.create(
        name="灯光项目", library_kind=LIBRARY_AUTOMATION, created_by=str(admin_user.id)
    )
    case = AutomationCase.objects.create(
        id="case-ok",
        project=project,
        title="用户登录",
        business_type="lighting",
        created_by=str(admin_user.id),
    )
    AutomationStep.objects.create(case=case, sort_order=1, action="进入登录页", assertion="已登录")

    response = _submit(
        admin_user,
        data={
            "title": "UI执行",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_source": "platform",
            "case_ids": json.dumps(["case-ok", "missing-case"]),
        },
    )

    assert response.status_code == 400
    assert Task.objects.count() == 0


def test_platform_cases_superuser_executes_another_users_case(admin_user, connectable_device):
    from backend.apps.case_manager.models import (
        LIBRARY_AUTOMATION,
        AutomationCase,
        AutomationStep,
        CaseProject,
    )

    other = get_user_model().objects.create_user(username="case-owner", password="x")
    project = CaseProject.objects.create(
        name="他人项目", library_kind=LIBRARY_AUTOMATION, created_by=str(other.id)
    )
    case = AutomationCase.objects.create(
        id="case-other",
        project=project,
        title="他人用例",
        business_type="lighting",
        created_by=str(other.id),
    )
    AutomationStep.objects.create(case=case, sort_order=1, action="进入登录页", assertion="已登录")

    response = _submit(
        admin_user,
        data={
            "title": "UI执行",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_source": "platform",
            "case_ids": json.dumps(["case-other"]),
        },
    )

    assert response.status_code == 200
    task = Task.objects.get(id=response.data["id"])
    assert task.case_identity["rows"][0]["id"] == "case-other"
    assert CaseProject.objects.get(id=project.id).created_by == str(other.id)


def test_platform_cases_normal_user_cannot_execute_another_users_case(connectable_device):
    from backend.apps.case_manager.models import (
        LIBRARY_AUTOMATION,
        AutomationCase,
        AutomationStep,
        CaseProject,
    )

    user = get_user_model().objects.create_user(username="case-reader", password="x")
    other = get_user_model().objects.create_user(username="case-owner-2", password="x")
    project = CaseProject.objects.create(
        name="他人项目", library_kind=LIBRARY_AUTOMATION, created_by=str(other.id)
    )
    case = AutomationCase.objects.create(
        id="case-other-2",
        project=project,
        title="他人用例",
        business_type="lighting",
        created_by=str(other.id),
    )
    AutomationStep.objects.create(case=case, sort_order=1, action="进入登录页", assertion="已登录")

    response = _submit(
        user,
        data={
            "title": "UI执行",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_source": "platform",
            "case_ids": json.dumps(["case-other-2"]),
        },
    )

    assert response.status_code == 400
    assert "无权限" in str(response.data) or "不存在" in str(response.data)
    assert Task.objects.count() == 0


def test_platform_cases_reject_case_without_steps(admin_user, connectable_device):
    from backend.apps.case_manager.models import (
        LIBRARY_AUTOMATION,
        AutomationCase,
        CaseProject,
    )

    project = CaseProject.objects.create(
        name="灯光项目", library_kind=LIBRARY_AUTOMATION, created_by=str(admin_user.id)
    )
    AutomationCase.objects.create(
        id="case-empty-steps",
        project=project,
        title="没有步骤的用例",
        business_type="lighting",
        created_by=str(admin_user.id),
    )

    response = _submit(
        admin_user,
        data={
            "title": "UI执行",
            "workflow_id": 7,
            "device_serial": "R5CT62RH88F",
            "case_source": "platform",
            "case_ids": json.dumps(["case-empty-steps"]),
        },
    )

    assert response.status_code == 400
    assert Task.objects.count() == 0


def test_release_version_is_recorded_only_for_sop(admin_user, monkeypatch, connectable_device):
    from backend.apps.ai_assistant.models import AssistantRelease

    AssistantRelease.objects.create(
        target_kind="workflow",
        target_id="7",
        version=4,
        payload={},
    )

    def _workflow(orchestration: str):
        return type(
            "Workflow",
            (),
            {
                "id": 7,
                "name": "回归工作流",
                "release_state": "published",
                "kind": "ui_automation",
                "orchestration": orchestration,
            },
        )()

    monkeypatch.setattr(
        "backend.apps.ai_assistant.api.get_sop_workflow", lambda workflow_id: _workflow("sop")
    )
    sop = _submit(
        admin_user,
        data={"title": "SOP 任务", "workflow_id": 7, "device_serial": "R5CT62RH88F"},
        files={"config": _yaml_file()},
    )
    assert sop.status_code == 200
    assert Task.objects.get(id=sop.data["id"]).release_version == 4

    monkeypatch.setattr(
        "backend.apps.ai_assistant.api.get_sop_workflow", lambda workflow_id: _workflow("goal")
    )
    goal = _submit(
        admin_user,
        data={"title": "目标任务", "workflow_id": 7, "device_serial": "R5CT62RH88F"},
        files={"config": _yaml_file()},
    )
    assert goal.status_code == 200
    assert Task.objects.get(id=goal.data["id"]).release_version is None


def test_rejects_draft_workflow(admin_user, monkeypatch, connectable_device):
    draft = type(
        "Workflow",
        (),
        {
            "id": 8,
            "name": "草稿工作流",
            "release_state": "draft",
            "kind": "ui_automation",
            "orchestration": "sop",
        },
    )()
    monkeypatch.setattr("backend.apps.ai_assistant.api.get_sop_workflow", lambda workflow_id: draft)

    response = _submit(
        admin_user,
        data={"title": "草稿任务", "workflow_id": 8, "device_serial": "R5CT62RH88F"},
        files={"config": _yaml_file()},
    )

    assert response.status_code == 400
    assert "尚未发布" in str(response.data)
    assert Task.objects.count() == 0
