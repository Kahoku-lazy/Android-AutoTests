from __future__ import annotations

from datetime import datetime
from decimal import Decimal

import pytest

from backend.apps.dashboard.ai_usage import ai_usage_stats
from backend.apps.dashboard.views import _build_stats_payload
from backend.apps.usage_ledger.models import ModelUsage

pytestmark = [pytest.mark.django_db, pytest.mark.unit]

_DEAD_AI_USAGE_KEYS = ("by_role", "agents", "archived_hourly_cost")


def _seed_ledger() -> None:
    ModelUsage.objects.create(
        event_id="agent-usage:1",
        occurred_at=datetime(2026, 10, 20, 16, 0, 0),
        provider="deepseek",
        category="LLM",
        model="deepseek-flash",
        source="task",
        execution_id="1",
        input_tokens=1000,
        cache_input_tokens=400,
        output_tokens=50,
        total_tokens=1050,
        cost_total=Decimal("0.01000000"),
        pricing_status="priced",
    )
    ModelUsage.objects.create(
        event_id="agent-usage:2",
        occurred_at=datetime(2026, 10, 20, 16, 1, 0),
        provider="deepseek",
        category="LLM",
        model="deepseek-flash",
        source="task",
        execution_id="1",
        input_tokens=200,
        cache_input_tokens=100,
        output_tokens=20,
        total_tokens=220,
        cost_total=Decimal("0.00200000"),
        pricing_status="priced",
    )


_ZERO_TASK_COUNTS = {"total": 0, "today": 0, "running": 0, "pending": 0}


def test_usage_stats_sums_ledger_rows_without_dead_keys():
    _seed_ledger()

    stats = ai_usage_stats(_ZERO_TASK_COUNTS)

    for key in _DEAD_AI_USAGE_KEYS:
        assert key not in stats
    assert stats["input_tokens"]["total"] == 1200
    assert stats["cache_hit_tokens"]["total"] == 500
    assert stats["output_tokens"]["total"] == 70
    assert stats["deepseek_cost"]["total"] == 0.012


def test_stats_payload_drops_dead_top_level_and_chart_fields():
    _seed_ledger()

    payload = _build_stats_payload("1")

    assert "usage_ledger" not in payload
    assert "recent_activities" in payload
    assert "voice_by_model" not in payload["charts"]["ai_tokens"]
    assert "ops" not in payload
    assert "execution" not in payload["charts"]
    assert "today_usage" not in payload["charts"]
    assert "execution_summary" not in payload
    assert "recent_tasks" not in payload
