from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.dashboard import views
from backend.apps.dashboard.ai_usage import ai_daily_series

pytestmark = [pytest.mark.django_db, pytest.mark.unit]

_DATA_PREFIXES = ("SELECT", "INSERT", "UPDATE", "DELETE")


@pytest.fixture(autouse=True)
def _clear_stats_cache():
    views._STATS_CACHE.clear()
    yield
    views._STATS_CACHE.clear()


@pytest.fixture
def viewer():
    return get_user_model().objects.create_user(username="dash-budget", password="x")


def _call(user):
    request = APIRequestFactory().get("/api/dashboard/stats/")
    force_authenticate(request, user=user)
    return views.DashboardStatsAPIView.as_view()(request)


def _data_statements(captured):
    return [
        query["sql"]
        for query in captured
        if query["sql"].lstrip().upper().startswith(_DATA_PREFIXES)
    ]


def _ledger_queries(fn, *args):
    with CaptureQueriesContext(connection) as ctx:
        fn(*args)
    return [query["sql"] for query in ctx.captured_queries if "ai_usage_records" in query["sql"]]


def _query_plan(sql: str) -> str:
    with connection.cursor() as cursor:
        cursor.execute(f"EXPLAIN QUERY PLAN {sql}")
        rows = cursor.fetchall()
    return " | ".join(str(row[3]) for row in rows)


def test_stats_stays_within_query_budget(viewer):
    with CaptureQueriesContext(connection) as ctx:
        response = _call(viewer)

    assert response.status_code == 200
    assert len(_data_statements(ctx.captured_queries)) <= 15


def test_stats_stays_within_query_budget_when_workflow_tasks_exist(viewer):
    from backend.apps.ai_assistant.models import AISopWorkflow
    from backend.apps.task_list.models import Task

    workflow = AISopWorkflow.objects.create(name="巡检流")
    Task.objects.create(
        title="带工作流",
        task_kind="assistant_sop",
        status="completed",
        workflow_id=workflow.id,
        created_by=str(viewer.id),
    )

    with CaptureQueriesContext(connection) as ctx:
        viewer_response = _call(viewer)

    assert viewer_response.status_code == 200
    progress = viewer_response.data["charts"]["workflow_progress"]
    assert [row["name"] for row in progress] == ["巡检流"]
    assert len(_data_statements(ctx.captured_queries)) <= 16


def test_ledger_queries_filter_on_occurred_at_range_and_use_index():
    queries = _ledger_queries(ai_daily_series, "1")

    assert queries

    for sql in queries:
        assert "DATE(`ai_usage_records`.`occurred_at`)" not in sql.split("WHERE", 1)[-1]
        plan = _query_plan(sql)
        assert "idx_usage_time" in plan
        assert "SCAN ai_usage_records" not in plan


def test_response_is_internally_consistent_across_repeated_calls(viewer):
    for _ in range(20):
        views._STATS_CACHE.clear()
        data = _call(viewer).data

        ai = data["ai_usage"]
        assert ai["total_tokens"]["today"] == (
            ai["input_tokens"]["today"] + ai["output_tokens"]["today"]
        )


def test_aggregation_runs_inside_one_transaction(viewer, monkeypatch):
    seen = {}
    original = views.ai_daily_series

    def probe(*args, **kwargs):
        seen["atomic"] = connection.in_atomic_block
        return original(*args, **kwargs)

    monkeypatch.setattr(views, "ai_daily_series", probe)

    _call(viewer)

    assert seen.get("atomic") is True


def test_daily_series_uses_a_single_ledger_query():
    with CaptureQueriesContext(connection) as ctx:
        ai_daily_series("1")

    ledger_queries = [item for item in ctx.captured_queries if "ai_usage_records" in item["sql"]]
    assert len(ledger_queries) == 1
