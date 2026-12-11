from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.bug_manager import api as bug_api
from backend.apps.bug_manager.models import BugTicket
from backend.apps.bug_manager.views import (
    BugBatchStatusAPIView,
    BugClearAPIView,
    BugDetailAPIView,
    BugListAPIView,
    BugSyncAPIView,
)
from backend.apps.task_list.models import Task
from backend.models.constants import TaskKind, TaskStatus

pytestmark = [pytest.mark.api, pytest.mark.django_db]


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user(
        username="bug-api-user", password="x", is_superuser=True, is_staff=True
    )


@pytest.fixture
def task(user):
    return Task.objects.create(
        title="H6810 全功能测试",
        task_kind=TaskKind.DEVICE_CONTROL,
        status=TaskStatus.FAILED,
        result=json.dumps(
            {
                "status": "fail",
                "reason": "图片页未完成；涂鸦页未完成",
                "failed": ["图片页", "涂鸦页"],
            },
            ensure_ascii=False,
        ),
    )


def _call(view, method: str, user, *, path="/api/bugs/", data=None, **params):
    factory = APIRequestFactory()
    request = getattr(factory, method)(path, data, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return view.as_view()(request, **params)


def test_list_returns_summary_and_category_filter(user, task):
    bug_api.record_task_bugs(task)

    response = _call(BugListAPIView, "get", user, data=None)
    assert response.status_code == 200
    assert response.data["summary"]["total"] == 2
    assert response.data["summary"]["ui_automation"] == 2
    assert response.data["total"] == 2
    assert response.data["items"][0]["task_id"] == task.id
    assert response.data["items"][0]["bug_no"].startswith("BUG-")

    filtered = _call(
        BugListAPIView,
        "get",
        user,
        data={"category": "case_authoring"},
    )
    assert filtered.status_code == 200
    assert filtered.data["total"] == 0


def test_list_filters_by_status_and_keyword(user, task):
    bug_api.record_task_bugs(task)
    ticket = BugTicket.objects.filter(task_id=task.id).first()
    ticket.status = BugTicket.STATUS_RESOLVED
    ticket.save(update_fields=["status"])

    response = _call(
        BugListAPIView,
        "get",
        user,
        data=None,
    )
    assert response.status_code == 200

    factory = APIRequestFactory()
    request = factory.get("/api/bugs/", {"status": "resolved"})
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    resolved = BugListAPIView.as_view()(request)
    assert resolved.status_code == 200
    assert resolved.data["total"] == 1


def test_detail_and_status_update(user, task):
    bug_api.record_task_bugs(task)
    ticket = BugTicket.objects.filter(task_id=task.id).first()

    detail = _call(BugDetailAPIView, "get", user, bug_id=ticket.id)
    assert detail.status_code == 200
    assert "图片页" in detail.data["detail"]
    assert detail.data["failure_steps"] == []
    assert detail.data["report_run"] == ""

    patched = _call(
        BugDetailAPIView,
        "patch",
        user,
        data={"status": "resolved"},
        bug_id=ticket.id,
    )
    assert patched.status_code == 200
    assert patched.data["status"] == "resolved"
    assert patched.data["resolved_at"]


def test_invalid_status_is_rejected(user, task):
    bug_api.record_task_bugs(task)
    ticket = BugTicket.objects.filter(task_id=task.id).first()

    response = _call(
        BugDetailAPIView,
        "patch",
        user,
        data={"status": "done"},
        bug_id=ticket.id,
    )

    assert response.status_code == 400
    ticket.refresh_from_db()
    assert ticket.status == BugTicket.STATUS_OPEN


def test_detail_returns_steps_and_report_only_while_task_exists(user):
    task = Task.objects.create(
        title="工作流",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.FAILED,
        result=json.dumps(
            {
                "failed_steps": [
                    {
                        "seq": 1,
                        "name": "回到桌面",
                        "expected": "能看见 dock",
                        "actual": "没看到 dock",
                        "attempts": 3,
                        "kind": "verdict",
                    }
                ],
                "report_run": "20261117_120000",
                "report_name": "report.html",
            },
            ensure_ascii=False,
        ),
    )
    bug_api.record_task_bugs(task)
    ticket = BugTicket.objects.get(task_id=task.id)

    detail = _call(BugDetailAPIView, "get", user, bug_id=ticket.id)

    assert detail.status_code == 200
    assert detail.data["failure_steps"][0]["expected"] == "能看见 dock"
    assert detail.data["report_run"] == "20261117_120000"
    assert detail.data["report_name"] == "report.html"

    task.delete()
    after = _call(BugDetailAPIView, "get", user, bug_id=ticket.id)
    assert after.data["report_run"] == ""
    assert after.data["failure_steps"][0]["name"] == "回到桌面"


def test_missing_ticket_returns_404(user):
    response = _call(BugDetailAPIView, "get", user, bug_id=999999)

    assert response.status_code == 404


def test_sync_backfills_and_is_idempotent(user, task):
    first = _call(BugSyncAPIView, "post", user, path="/api/bugs/sync/", data={})
    second = _call(BugSyncAPIView, "post", user, path="/api/bugs/sync/", data={})

    assert first.status_code == 200
    assert first.data["created"] == 2
    assert second.data["created"] == 0
    assert BugTicket.objects.filter(task_id=task.id).count() == 2


def test_batch_status_updates_selected_and_persists(user, task):
    bug_api.record_task_bugs(task)
    ids = list(BugTicket.objects.filter(task_id=task.id).values_list("id", flat=True))

    response = _call(
        BugBatchStatusAPIView,
        "post",
        user,
        path="/api/bugs/batch-status/",
        data={"ids": ids, "status": "resolved"},
    )

    assert response.status_code == 200
    assert response.data["updated"] == len(ids)
    rows = list(BugTicket.objects.filter(id__in=ids))
    assert all(row.status == BugTicket.STATUS_RESOLVED for row in rows)
    assert all(row.resolved_at is not None for row in rows)


def test_batch_status_rejects_empty_selection(user, task):
    bug_api.record_task_bugs(task)

    response = _call(
        BugBatchStatusAPIView,
        "post",
        user,
        path="/api/bugs/batch-status/",
        data={"ids": [], "status": "resolved"},
    )

    assert response.status_code == 400
    assert BugTicket.objects.filter(task_id=task.id, status=BugTicket.STATUS_RESOLVED).count() == 0


def test_list_returns_report_locator(user):
    task = Task.objects.create(
        title="工作流",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.FAILED,
        result=json.dumps(
            {
                "failed_steps": [{"seq": 1, "name": "回桌面", "kind": "verdict"}],
                "report_run": "20261207_150000",
                "report_name": "run.report.json",
            },
            ensure_ascii=False,
        ),
    )
    bug_api.record_task_bugs(task)

    response = _call(BugListAPIView, "get", user)

    assert response.status_code == 200
    assert response.data["items"][0]["report_run"] == "20261207_150000"
    assert response.data["items"][0]["report_name"] == "run.report.json"


def test_list_distribution_follows_filters(user, task):
    bug_api.record_task_bugs(task)

    full = _call(BugListAPIView, "get", user)
    assert full.data["owners"] == [{"name": "未知", "count": 2}]

    factory = APIRequestFactory()
    request = factory.get("/api/bugs/", {"category": "case_authoring"})
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    filtered = BugListAPIView.as_view()(request)

    assert filtered.status_code == 200
    assert filtered.data["summary"]["total"] == 2
    assert filtered.data["distribution"]["total"] == 0
    assert filtered.data["distribution"]["case_authoring"] == 0
    assert filtered.data["owners"] == []


def test_clear_bugs_removes_all_and_keeps_tasks(user, task):
    bug_api.record_task_bugs(task)
    assert BugTicket.objects.count() >= 1

    response = _call(BugClearAPIView, "post", user, path="/api/bugs/clear/")

    assert response.status_code == 200
    assert response.data["deleted"] >= 1
    assert BugTicket.objects.count() == 0
    assert Task.objects.filter(pk=task.pk).exists()

    listed = _call(BugListAPIView, "get", user, data=None)
    assert listed.data["total"] == 0
    assert listed.data["summary"]["total"] == 0

    resync = _call(BugSyncAPIView, "post", user, path="/api/bugs/sync/")
    assert resync.status_code == 200
    assert resync.data["created"] >= 1
    assert BugTicket.objects.count() >= 1
