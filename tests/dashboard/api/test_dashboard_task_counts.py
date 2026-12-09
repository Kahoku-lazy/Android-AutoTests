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


def _seed_tasks(user) -> None:
    for status in _STATUSES:
        Task.objects.create(
            title=f"task-{status}",
            task_kind="assistant_sop",
            status=status,
            created_by=str(user.id),
        )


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
    _seed_tasks(viewer)

    dashboard = _dashboard_stats(viewer).data
    task_list_response = _task_list_stats(viewer)
    task_list = task_list_response.data

    assert "running" in task_list, (task_list_response.status_code, task_list)
    assert dashboard["runs"]["active"] == task_list["running"]
    assert dashboard["runs"]["pending"] == task_list["pending"]
    assert dashboard["ai_usage"]["task_count"]["total"] == task_list["total"]


def test_six_statuses_bucket_into_running_pending_only(viewer):
    _seed_tasks(viewer)

    dashboard = _dashboard_stats(viewer).data

    assert dashboard["runs"]["active"] == 1
    assert dashboard["runs"]["pending"] == 1
    assert dashboard["ai_usage"]["task_count"]["total"] == len(_STATUSES)
    assert dashboard["ai_usage"]["task_count"]["today"] == len(_STATUSES)


def test_dashboard_hides_other_users_tasks_but_keeps_platform_cost(viewer):
    from decimal import Decimal

    from django.utils import timezone

    from backend.apps.usage_ledger.api import record_usage

    other = get_user_model().objects.create_user(username="dash-other", password="x")
    Task.objects.create(
        title="mine-running",
        task_kind="assistant_sop",
        status="running",
        created_by=str(viewer.id),
    )
    Task.objects.create(
        title="theirs-running",
        task_kind="assistant_sop",
        status="running",
        created_by=str(other.id),
    )
    now = timezone.now()
    record_usage(
        event_id="ledger-mine",
        provider="deepseek",
        model="deepseek-v4-flash",
        occurred_at=now,
        input_tokens=10,
        output_tokens=2,
        cost_total=Decimal("1.00000000"),
        pricing_status="priced",
        source="task",
        execution_id="mine",
    )
    record_usage(
        event_id="ledger-theirs",
        provider="deepseek",
        model="deepseek-v4-flash",
        occurred_at=now,
        input_tokens=20,
        output_tokens=4,
        cost_total=Decimal("2.00000000"),
        pricing_status="priced",
        source="task",
        execution_id="theirs",
    )

    dashboard = _dashboard_stats(viewer).data
    activities = views.platform_activities(str(viewer.id), limit=10)

    assert dashboard["runs"]["active"] == 1
    assert dashboard["ai_usage"]["task_count"]["total"] == 1
    assert dashboard["ai_usage"]["deepseek_cost"]["total"] == 3.0
    assert [item["action"] for item in activities] == ["助手任务: mine-running"]
