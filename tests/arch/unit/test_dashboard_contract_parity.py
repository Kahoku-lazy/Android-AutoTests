from __future__ import annotations

import re

from pathlib import Path

from backend.apps.dashboard.serializers import DashboardStatsSerializer

REPO_ROOT = Path(__file__).resolve().parents[3]
TS_TYPES = REPO_ROOT / "frontend" / "src" / "shared" / "types" / "dashboard.ts"


def _ts_top_level_keys() -> set[str]:
    text = TS_TYPES.read_text(encoding="utf-8")
    block = text.split("export interface DashboardRawData {", 1)[1]
    body = block.split("\n}", 1)[0]
    return set(re.findall(r"^\s{2}([a-z_]+)\??:", body, re.M))


def test_serializer_matches_frontend_raw_type():
    serializer_keys = set(DashboardStatsSerializer().fields)
    frontend_keys = _ts_top_level_keys()

    assert serializer_keys == frontend_keys
    assert "recent_activities" in serializer_keys
    assert "models" in serializer_keys
    assert "ops" not in serializer_keys
