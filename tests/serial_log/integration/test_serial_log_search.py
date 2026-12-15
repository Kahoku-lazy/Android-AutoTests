from __future__ import annotations

import json

from datetime import datetime, timedelta
from pathlib import Path

import pytest

from django.test import override_settings

from backend.apps.serial_log import api
from backend.apps.serial_log.models import LogPort
from engines.ae_harness.tools.serial_log import build_serial_log_tools
from engines.uart_log import query
from utils.logs import capture_file_path

pytestmark = pytest.mark.integration

SPECS = [{"port": 7005, "sku": "H6810", "origin": "config", "enabled": True, "listening": True}]


def _line(stamp: str, message: str, *, sku: str = "H6810", port: int = 7005) -> str:
    return f"{stamp} - uart.{sku}.{port} - INFO - {message}"


def _write(directory: Path, lines: list[str], *, sku: str = "H6810", port: int = 7005) -> Path:
    path = capture_file_path(sku, port, directory)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _search(directory: Path, **params) -> dict:
    return query.search(params, SPECS, directory=directory)


def _payload(result) -> dict:
    return json.loads(result.content[0].text)


def test_list_serial_logs_reports_each_port_and_coverage(tmp_path):
    _write(tmp_path, [_line("2026-11-10 10:00:00,000", "a", port=7005)], port=7005)
    _write(tmp_path, [_line("2026-11-10 09:00:00,000", "b", port=7006)], port=7006)
    specs = [
        {"port": 7005, "sku": "H6810", "origin": "config", "enabled": True, "listening": True},
        {"port": 7006, "sku": "H6810", "origin": "custom", "enabled": True, "listening": False},
        {"port": 7008, "sku": "EMPTY", "origin": "custom", "enabled": False, "listening": False},
    ]

    result = query.list_sources(specs, directory=tmp_path)
    by_port = {item["port"]: item for item in result["sources"]}

    assert result["status"] is True
    assert set(by_port) == {7005, 7006, 7008}
    assert by_port[7005]["coverage"]["start"] == "2026-11-10 10:00:00,000"
    assert by_port[7006]["origin"] == "custom" and by_port[7006]["listening"] is False
    assert by_port[7008]["files"] == 0 and by_port[7008]["bytes"] == 0
    assert by_port[7008]["coverage"] == {"start": "", "end": ""}


@pytest.mark.django_db
@override_settings(DEVICE_LOG_SOURCES='{"7005": {"sku": "H6810", "baud": 921600}}')
def test_list_port_specs_is_read_only():
    specs = api.list_port_specs()

    assert specs == [{"port": 7005, "sku": "H6810", "origin": "config", "enabled": True}]
    assert LogPort.objects.count() == 0


def test_search_time_formats_and_day_bounds(tmp_path):
    _write(
        tmp_path,
        [
            _line("2026-11-11 00:00:00,000", "day-start"),
            _line("2026-11-11 23:59:59,900", "day-end"),
            _line("2026-11-12 00:00:00,001", "next-day"),
        ],
    )

    result = _search(tmp_path, sku="H6810", start="2026/11/11", end="2026/11/11", pattern="day")

    assert result["conclusion"] == "ok"
    assert result["range"]["start"] == "2026-11-11 00:00:00,000"
    assert result["range"]["end"] == "2026-11-11 23:59:59,999"
    texts = [item["text"] for item in result["hits"]]
    assert "day-start" in texts and "day-end" in texts and "next-day" not in texts

    bad = _search(tmp_path, sku="H6810", start="昨天下午")
    assert bad["status"] is False and bad["conclusion"] == "bad_time"
    assert "YYYY" in bad["note"]

    too_late = _search(
        tmp_path, sku="H6810", start="2026-11-11 23:00:00", end="2026-11-11 22:00:00"
    )
    assert too_late["conclusion"] == "bad_time"


def test_search_time_only_and_relative_forms(tmp_path):
    now = datetime.now()
    recent = now - timedelta(hours=1)
    stamp = recent.strftime("%Y-%m-%d %H:%M:%S,") + f"{recent.microsecond // 1000:03d}"
    _write(tmp_path, [_line(stamp, "recent-event")])

    relative = _search(
        tmp_path, sku="H6810", start="-2h", span_seconds=7200, pattern="recent-event"
    )
    assert relative["conclusion"] == "ok"
    assert relative["range"]["tz"].startswith("+")

    today = now.strftime("%Y-%m-%d")
    clock_line = _line(f"{today} 08:00:00,000", "clock-event")
    _write(tmp_path, [_line(f"{today} 07:00:00,000", "clock-event"), clock_line])
    clock = _search(tmp_path, sku="H6810", start="08:00:00", end="08:00:01", pattern="clock-event")
    assert clock["range"]["start"] == f"{today} 08:00:00,000"
    assert [item["text"] for item in clock["hits"]] == ["clock-event"]


def test_search_lines_merges_same_millisecond_and_orders_desc(tmp_path):
    _write(
        tmp_path,
        [
            _line("2026-11-10 16:34:07,120", "first-a"),
            _line("2026-11-10 16:34:07,120", "first-b"),
            _line("2026-11-10 16:34:08,000", "second"),
        ],
    )

    result = _search(
        tmp_path,
        sku="H6810",
        start="2026-11-10 16:34:07",
        end="2026-11-10 16:34:09",
        pattern="",
    )

    assert result["matched"] == 3 and result["returned"] == 2
    assert result["hits"][0]["text"] == "second"
    assert result["hits"][1]["text"] == "first-a\nfirst-b"


def test_search_count_and_stats_modes(tmp_path):
    lines = [
        _line(f"2026-11-10 16:34:{index:02d},000", f"ram free heap size: {index}, psram free")
        for index in range(10)
    ]
    lines.append(_line("2026-11-10 16:34:20,000", "[error] device offline"))
    _write(tmp_path, lines)

    stats = _search(
        tmp_path, sku="H6810", start="2026-11-10 16:34:00", end="2026-11-10 16:34:30", mode="stats"
    )
    templates = {item["template"]: item for item in stats["stats"]["templates"]}
    assert stats["matched"] == 11
    assert templates["ram free heap size: <n>, psram free"]["count"] == 10
    assert stats["hits"] == []

    counts = _search(
        tmp_path, sku="H6810", start="2026-11-10 16:34:00", end="2026-11-10 16:34:30", mode="count"
    )
    assert counts["matched"] == 11
    assert counts["counts"]["granularity"] == "minute"
    assert sum(item["count"] for item in counts["counts"]["buckets"]) == 11
    assert counts["counts"]["first_hit"] == "2026-11-10 16:34:00,000"

    bad_mode = _search(tmp_path, sku="H6810", mode="average")
    assert bad_mode["conclusion"] == "bad_mode"


def test_search_exclude_limit_and_scan_cap(tmp_path):
    lines = [_line(f"2026-11-10 16:34:{index:02d},000", f"event {index}") for index in range(60)]
    lines.append(_line("2026-11-10 16:34:59,000", "ram free heap size: 1"))
    _write(tmp_path, lines)

    limited = _search(
        tmp_path,
        sku="H6810",
        start="2026-11-10 16:34:00",
        end="2026-11-10 16:35:00",
        pattern="event",
        limit=50,
    )
    assert limited["matched"] == 60 and limited["returned"] == 50
    assert limited["truncated"] is True and "limit" in limited["note"]
    assert limited["hits"][0]["text"] == "event 59"

    excluded = _search(
        tmp_path,
        sku="H6810",
        start="2026-11-10 16:34:00",
        end="2026-11-10 16:35:00",
        pattern=".*",
        exclude="event",
    )
    assert excluded["matched"] == 1
    assert [item["text"] for item in excluded["hits"]] == ["ram free heap size: 1"]

    capped = _search(
        tmp_path,
        sku="H6810",
        start="2026-11-10 16:34:00",
        end="2026-11-10 16:35:00",
        pattern="event",
        max_scan_lines=5,
    )
    assert capped["truncated"] is True and capped["scanned"]["lines"] <= 6


def test_search_coverage_boundaries_and_rotated_backups(tmp_path):
    base = _write(
        tmp_path,
        [_line("2026-11-10 10:00:00,000", "new-event")],
    )
    backup = base.with_name(base.name + ".1")
    backup.write_text(_line("2026-11-09 10:00:00,000", "old-event") + "\n", encoding="utf-8")

    rotated = _search(tmp_path, sku="H6810", start="2026-11-09", end="2026-11-09", pattern="old")
    assert rotated["conclusion"] == "ok"
    assert rotated["coverage"]["start"] == "2026-11-09 10:00:00,000"

    early = _search(tmp_path, sku="H6810", start="2026/10/13", end="2026/10/15", pattern="old")
    assert early["conclusion"] == "no_coverage"
    assert early["range"]["start"] == "2026-10-13 00:00:00,000"
    assert "2026-11-09" in early["note"] and "2026-11-10" in early["note"]

    partial = _search(
        tmp_path, sku="H6810", start="2026-11-08 12:00:00", end="2026-11-09 12:00:00", pattern="old"
    )
    assert partial["conclusion"] == "ok"
    assert "超出保留范围" in partial["note"]
    assert [item["text"] for item in partial["hits"]] == ["old-event"]


def test_search_errors_are_readable(tmp_path):
    _write(tmp_path, [_line("2026-11-10 10:00:00,000", "switch_off")])

    bad_regex = _search(tmp_path, sku="H6810", pattern="[unclosed")
    assert bad_regex["status"] is False and bad_regex["conclusion"] == "bad_regex"

    unknown = _search(tmp_path, sku="NOSUCH")
    assert unknown["status"] is False and unknown["conclusion"] == "unknown_sku"
    assert "H6810" in unknown["note"]

    missing = _search(tmp_path)
    assert missing["conclusion"] == "missing_target"

    unconfigured = _search(tmp_path, port=9999)
    assert unconfigured["conclusion"] == "port_not_configured"

    wide = _search(tmp_path, sku="H6810", start="2026-11-01", end="2026-11-05")
    assert wide["conclusion"] == "range_too_wide"
    wide_count = _search(tmp_path, sku="H6810", start="2026-11-01", end="2026-11-05", mode="count")
    assert wide_count["conclusion"] == "no_coverage"
    assert wide_count["status"] is True


def test_search_by_port_narrows_same_sku(tmp_path):
    _write(tmp_path, [_line("2026-11-10 10:00:00,000", "from-7005", port=7005)], port=7005)
    _write(tmp_path, [_line("2026-11-10 10:00:00,000", "from-7006", port=7006)], port=7006)
    specs = [
        {"port": 7005, "sku": "H6810", "origin": "config", "enabled": True},
        {"port": 7006, "sku": "H6810", "origin": "custom", "enabled": True},
    ]

    by_port = query.search(
        {
            "sku": "H6810",
            "port": 7006,
            "start": "2026-11-10",
            "end": "2026-11-10",
            "pattern": "from",
        },
        specs,
        directory=tmp_path,
    )
    assert [item["port"] for item in by_port["hits"]] == [7006]
    assert [item["text"] for item in by_port["hits"]] == ["from-7006"]

    port_only = query.search(
        {"port": 7005, "start": "2026-11-10", "end": "2026-11-10", "pattern": "from"},
        specs,
        directory=tmp_path,
    )
    assert port_only["sku"] == "H6810"
    assert [item["text"] for item in port_only["hits"]] == ["from-7005"]


async def test_serial_log_tools_envelope_and_readonly(tmp_path):
    target = _write(tmp_path, [_line("2026-11-10 10:00:00,000", "switch_off")])
    before = (target.read_bytes(), target.stat().st_mtime)
    specs = list(SPECS)

    class FakeLogPort:
        async def _list_logs(self) -> dict:
            return query.list_sources(specs, directory=tmp_path)

        async def _search_logs(self, params: dict) -> dict:
            return query.search(params, specs, directory=tmp_path)

    tools = {item.name: item for item in build_serial_log_tools(port=FakeLogPort())}
    assert set(tools) == {"list_serial_logs", "search_serial_log"}
    assert all(item.is_read_only for item in tools.values())

    listed = _payload(await tools["list_serial_logs"].call())
    assert listed["conclusion"] == "ok" and listed["sources"][0]["port"] == 7005

    found = _payload(
        await tools["search_serial_log"].call(
            sku="H6810", start="2026-11-10", end="2026-11-10", pattern="switch"
        )
    )
    assert found["conclusion"] == "ok"
    assert found["hits"][0]["text"] == "switch_off"
    assert (target.read_bytes(), target.stat().st_mtime) == before

    unavailable = build_serial_log_tools(port=None)
    assert _payload(await unavailable[0].call())["conclusion"] == "unavailable"
