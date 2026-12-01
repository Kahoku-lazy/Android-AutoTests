from __future__ import annotations

from datetime import datetime

import pytest

from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.dashboard import views
from backend.apps.dashboard.ai_usage import ai_daily_series, ai_today_usage_slots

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
    assert len(_data_statements(ctx.captured_queries)) <= 14


def test_operator_stats_stays_within_query_budget(viewer):
    operator = get_user_model().objects.create_superuser(username="dash-ops-budget", password="x")

    with CaptureQueriesContext(connection) as ctx:
        response = _call(operator)

    assert response.status_code == 200
    assert len(_data_statements(ctx.captured_queries)) <= 15


def test_ledger_queries_filter_on_occurred_at_range_and_use_index():
    daily_queries = _ledger_queries(ai_daily_series, "1")
    today_queries = _ledger_queries(ai_today_usage_slots, "1")

    queries = daily_queries + today_queries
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
        slots = data["charts"]["today_usage"]["tokens"]
        assert ai["total_tokens"]["today"] == sum(value for value in slots if value is not None)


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


def test_task_execution_chart_aggregates_in_sql():
    with CaptureQueriesContext(connection) as ctx:
        views.ai_task_daily_execution("1")

    task_queries = [item["sql"] for item in ctx.captured_queries if "task_tasks" in item["sql"]]
    assert len(task_queries) == 1
    assert "COUNT(" in task_queries[0].upper()
    assert "GROUP BY" in task_queries[0].upper()


def test_task_execution_chart_buckets_by_created_date():
    from django.utils import timezone

    from backend.apps.task_list.models import Task

    now = timezone.now()
    tasks = [
        Task.objects.create(title="成功", task_kind="assistant_sop", status="completed"),
        Task.objects.create(title="失败", task_kind="assistant_sop", status="failed"),
        Task.objects.create(title="中断", task_kind="assistant_sop", status="interrupted"),
        Task.objects.create(title="取消", task_kind="assistant_sop", status="cancelled"),
    ]
    Task.objects.filter(pk__in=[task.pk for task in tasks]).update(created_at=now)

    chart = views.ai_task_daily_execution("1")

    assert chart["success"][-1] == 1
    assert chart["failed"][-1] == 1
    assert sum(chart["success"]) == 1
    assert sum(chart["failed"]) == 1


def test_today_slots_are_calibrated_on_naive_local_day():
    slots = ai_today_usage_slots("1", now=datetime(2026, 12, 1, 10, 15, 0))

    assert len(slots["tokens"]) == 24
    assert slots["tokens"][9] is not None
    assert slots["tokens"][10] is None
    assert slots["current"]["hour"] == pytest.approx(10.25, abs=0.01)
