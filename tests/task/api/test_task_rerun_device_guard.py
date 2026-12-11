from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.test import Client

from backend.apps.task_list import api
from backend.apps.task_list.models import Task
from backend.models.constants import TaskKind, TaskStatus
from backend.shared.auth.jwt_auth import create_access_token

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_DEVICE_GONE = "选中的设备已断开，任务无法开始"


@pytest.fixture
def owner(db):
    return get_user_model().objects.create_user(username="rerun-owner", password="pass")


def _client(user) -> Client:
    return Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(user.pk)))


def _post_rerun(user, task_id: int):
    return _client(user).post(f"/api/tasks/{task_id}/rerun/")


def _make_task(owner, *, kind: str, status: str, device_serial: str) -> Task:
    return Task.objects.create(
        title="重跑用例",
        task_kind=TaskKind.ASSISTANT_SOP,
        kind=kind,
        status=status,
        device_serial=device_serial,
        created_by=str(owner.pk),
        orchestration="goal" if kind != "ui_automation" else "sop",
    )


def test_rerun_material_task_without_device_is_allowed(owner, monkeypatch):
    created: list[Task] = []

    def fake_rerun(task: Task) -> Task:
        created.append(task)
        return task

    monkeypatch.setattr(api, "rerun_task", fake_rerun)
    monkeypatch.setattr(api, "dispatch_case_authoring", lambda task: task)
    task = _make_task(owner, kind="case_authoring", status=TaskStatus.FAILED, device_serial="")

    response = _post_rerun(owner, task.id)

    assert response.status_code == 200
    assert created and created[0].id == task.id


def test_rerun_ui_task_with_disconnected_device_is_rejected(owner, monkeypatch):
    monkeypatch.setattr(api, "dispatch_device", lambda serial: serial)
    task = _make_task(
        owner, kind="ui_automation", status=TaskStatus.FAILED, device_serial="NOSUCHDEVICE"
    )

    response = _post_rerun(owner, task.id)

    assert response.status_code == 400
    assert response.json()["message"] == _DEVICE_GONE
