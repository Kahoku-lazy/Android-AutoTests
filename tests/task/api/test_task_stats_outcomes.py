from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.task_list import api
from backend.apps.task_list.models import Task
from backend.apps.task_list.views import AgentTaskStatsAPIView
from backend.models.constants import TaskKind, TaskStatus

pytestmark = [pytest.mark.django_db, pytest.mark.api]

STATUS_PLAN = {
    TaskStatus.COMPLETED: 9,
    TaskStatus.FAILED: 1,
    TaskStatus.RUNNING: 2,
    TaskStatus.CANCELLED: 3,
    TaskStatus.INTERRUPTED: 2,
}


def _seed(user, plan: dict[str, int]) -> None:
    for status, count in plan.items():
        for index in range(count):
            task = api.create_task(
                title=f"{status}-{index}",
                goal="统计口径",
                task_kind=TaskKind.ASSISTANT_SOP,
                created_by=str(user.id),
            )
            Task.objects.filter(pk=task.id).update(status=status)


def _stats(user) -> dict:
    request = APIRequestFactory().get("/api/tasks/stats/")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    response = AgentTaskStatsAPIView.as_view()(request)
    assert response.status_code == 200
    return response.data


def test_task_stats_excludes_cancelled_and_interrupted_from_success_rate():
    user = get_user_model().objects.create_user(username="Kahoku", password="pass")
    _seed(user, STATUS_PLAN)

    data = _stats(user)

    assert data["total"] == 17
    assert data["success"] == 9
    assert data["failed"] == 1
    assert data["finished"] == 10
    assert data["success_rate"] == 90.0
    assert data["running"] == 2
    assert data["cancelled"] == 3
    assert data["interrupted"] == 2


def test_task_stats_reports_zero_rate_when_only_invalid_tasks_exist():
    user = get_user_model().objects.create_user(username="Kahoku", password="pass")
    _seed(user, {TaskStatus.CANCELLED: 3, TaskStatus.INTERRUPTED: 2})

    data = _stats(user)

    assert data["total"] == 5
    assert data["finished"] == 0
    assert data["success_rate"] == 0.0
    assert data["cancelled"] == 3
    assert data["interrupted"] == 2
