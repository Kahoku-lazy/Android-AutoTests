from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.dashboard import views
from backend.apps.task_list.models import Task
from backend.apps.task_list.views import AgentTaskStatsAPIView

pytestmark = [pytest.mark.django_db, pytest.mark.unit]

_STATUSES = ("completed", "failed", "interrupted", "cancelled", "running", "pending")


@pytest.fixture(autouse=True)
def _clear_stats_cache():
    views._STATS_CACHE.clear()
    yield
    views._STATS_CACHE.clear()


@pytest.fixture
def viewer():
    return get_user_model().objects.create_user(username="dash-task-scope", password="x")


def _seed_tasks() -> None:
    for status in _STATUSES:
        Task.objects.create(title=f"task-{status}", task_kind="assistant_sop", status=status)


def _dashboard_stats(user):
    request = APIRequestFactory().get("/api/dashboard/stats/")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return views.DashboardStatsAPIView.as_view()(request)


def _task_list_stats(user):
    request = APIRequestFactory().get("/api/tasks/stats/")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return AgentTaskStatsAPIView.as_view()(request)


def test_dashboard_and_task_list_agree_on_task_counts(viewer):
    _seed_tasks()

    dashboard = _dashboard_stats(viewer).data
    task_list_response = _task_list_stats(viewer)
    task_list = task_list_response.data

    assert "running" in task_list, (task_list_response.status_code, task_list)
    assert dashboard["runs"]["active"] == task_list["running"]
    assert dashboard["runs"]["pending"] == task_list["pending"]
    assert dashboard["ai_usage"]["task_count"]["total"] == task_list["total"]


def test_six_statuses_bucket_into_running_pending_only(viewer):
    _seed_tasks()

    dashboard = _dashboard_stats(viewer).data

    assert dashboard["runs"]["active"] == 1
    assert dashboard["runs"]["pending"] == 1
    assert dashboard["ai_usage"]["task_count"]["total"] == len(_STATUSES)
    assert dashboard["ai_usage"]["task_count"]["today"] == len(_STATUSES)
