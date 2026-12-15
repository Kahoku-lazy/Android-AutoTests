from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _isolate_report_roots(tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", tmp_path / "reports")
    monkeypatch.setattr(
        "engines.backend_bridge.reports.ASSISTANT_LOG_ROOT", tmp_path / "assistants"
    )
