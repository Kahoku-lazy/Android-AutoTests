from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.test import Client

from backend.apps.ai_assistant.models import AIAssistantThread
from backend.apps.task_list.models import Task
from backend.models.constants import TaskKind, TaskStatus
from backend.shared.auth.jwt_auth import create_access_token

pytestmark = [pytest.mark.integration, pytest.mark.django_db]

_RUN = "20261203_190000"
_STEM = "20261203_190000_sop_bound"
_NAME = f"{_STEM}.report.json"
_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000004000000040806000000"
    "8d6b8e9b0000001549444154789c63fccfc0f09f8181818111c50000"
    "1e1903015f1bdac10000000049454e44ae426082"
)


@pytest.fixture
def auth_client(db):
    user = get_user_model().objects.create_user(username="doc-user", password="x")
    return Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(user.pk)))


@pytest.fixture
def report_root(tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", tmp_path)
    run_dir = tmp_path / _RUN
    media_dir = run_dir / f"{_STEM}.media"
    media_dir.mkdir(parents=True)
    (media_dir / "shot.png").write_bytes(_PNG)
    (run_dir / f"{_STEM}.jsonl").write_text(
        "\n".join(
            json.dumps(row, ensure_ascii=False)
            for row in (
                {"event": "reply_start", "t_ms": 0},
                {"event": "ToolCallEndEvent", "t_ms": 12.5, "name": "adb_tap"},
                {"event": "ToolResultEndEvent", "t_ms": 30.0, "state": "success"},
            )
        )
        + "\n",
        encoding="utf-8",
    )
    document = {
        "schema": "agent-report/1",
        "meta": {"task": "登录并下单", "title": "", "verdict": "通过", "ok": True, "cost_s": 8.5},
        "summary": {
            "tool_calls": 1,
            "failed": 0,
            "screenshots": 1,
            "tokens": {"input": 10, "output": 5, "total": 15},
        },
        "checks": [{"subject": "登录成功", "description": "首页出现"}],
        "media": {"dir": f"{_STEM}.media"},
        "phases": [
            {
                "name": "登录",
                "count": 1,
                "roles": 0,
                "blocks": [
                    {"role": "", "label": "", "agent": "", "items": [{"kind": "tool", "step": 1}]}
                ],
            }
        ],
        "steps": [
            {
                "index": 1,
                "tool": "adb_tap",
                "images": [{"key": "shot.png", "media_type": "image/png"}],
                "input": "{}",
                "output": "ok",
            }
        ],
        "spans": [
            {
                "kind": "tool",
                "name": "adb_tap",
                "round": 1,
                "start_ms": 0.0,
                "end_ms": 12.5,
                "state": "success",
                "step": 1,
            }
        ],
        "events_digest": {
            "total": 3,
            "by_type": {"reply_start": 1, "ToolCallEndEvent": 1, "ToolResultEndEvent": 1},
        },
        "final_text": "完成",
    }
    (run_dir / _NAME).write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    Task.objects.create(
        title="登录并下单",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        result=json.dumps(
            {"status": "success", "report_run": _RUN, "report_name": _NAME},
            ensure_ascii=False,
        ),
    )
    return tmp_path


def _data(response):
    return json.loads(response.content)["data"]


def test_document_meta_is_default_part(auth_client, report_root):
    response = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/")

    body = _data(response)
    assert body["schema"] == "agent-report/1"
    assert body["meta"]["task"] == "登录并下单"
    assert body["summary"]["tokens"]["total"] == 15
    assert body["parts"] == {"report": True, "trace": True, "events": True, "raw": True}
    assert "phases" not in body


def test_document_report_and_trace_parts(auth_client, report_root):
    report = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=report"))
    trace = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=trace"))
    raw = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=raw"))

    assert report["phases"][0]["name"] == "登录"
    assert report["steps"][0]["tool"] == "adb_tap"
    assert "phases" not in trace
    assert trace["spans"][0]["name"] == "adb_tap"
    assert raw["files"] == {"document": _NAME, "record": f"{_STEM}.jsonl"}
    assert {section["key"] for section in raw["sections"]} == {
        "schema",
        "meta",
        "summary",
        "checks",
        "phases",
        "steps",
        "spans",
        "events_digest",
    }


def test_document_events_page_by_cursor(auth_client, report_root):
    first = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=events&limit=2"))
    assert [row["event"] for row in first["items"]] == ["reply_start", "ToolCallEndEvent"]
    assert first["cursor"] == "2"

    second = _data(
        auth_client.get(
            f"/api/reports/{_RUN}/{_NAME}/document/?part=events&limit=2&cursor={first['cursor']}"
        )
    )
    assert [row["event"] for row in second["items"]] == ["ToolResultEndEvent"]
    assert second["cursor"] == ""


def test_events_prefer_full_event_copy(auth_client, report_root):
    events_path = report_root / _RUN / f"{_STEM}.events.jsonl"
    events_path.write_text(
        "\n".join(json.dumps({"type": f"Event{index}"}) for index in range(3)) + "\n",
        encoding="utf-8",
    )

    rows = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=events&limit=2"))[
        "items"
    ]

    assert [row["type"] for row in rows] == ["Event0", "Event1"]
    raw = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=raw"))
    assert raw["files"]["events"] == f"{_STEM}.events.jsonl"


def test_document_rejects_unknown_part_and_missing_report(auth_client, report_root):
    bad = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=everything")
    missing = auth_client.get(f"/api/reports/{_RUN}/nope.report.json/document/")

    assert bad.status_code == 400
    assert missing.status_code == 404


def test_media_serves_bytes_with_cache_header(auth_client, report_root):
    response = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/media/shot.png/")

    assert response.status_code == 200
    assert response["Content-Type"] == "image/png"
    assert response["Cache-Control"] == "private, max-age=86400"
    assert b"".join(response.streaming_content) == _PNG


def test_media_rejects_traversal_and_missing_key(auth_client, report_root):
    traversal_url = "/api/reports/" + _RUN + "/" + _NAME + "/media/" + "..%2F" + _STEM + ".jsonl/"
    traversal = auth_client.get(traversal_url)
    missing = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/media/none.png/")

    assert traversal.status_code in {400, 404}
    assert missing.status_code == 404


def test_agent_report_document_is_served(db, tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.ASSISTANT_LOG_ROOT", tmp_path)
    user = get_user_model().objects.create_user(username="agent-owner", password="x")
    client = Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(user.pk)))
    thread = AIAssistantThread.objects.create(
        thread_id="t-20261203",
        assistant_id="a-20261203",
        user_id=str(user.pk),
        status=AIAssistantThread.STATUS_DONE,
    )
    folder = tmp_path / thread.assistant_id / thread.thread_id / "20261203_191500"
    folder.mkdir(parents=True)
    document = {
        "schema": "agent-report/1",
        "meta": {"task": "助手任务", "verdict": "通过", "ok": True, "cost_s": 1.0},
        "summary": {"tool_calls": 0, "failed": 0, "screenshots": 0, "tokens": {"total": 0}},
        "checks": [],
        "media": {"dir": "media"},
        "phases": [],
        "steps": [],
        "spans": [],
        "events_digest": {"total": 0, "by_type": {}},
    }
    (folder / "20261203_191500_assistant.report.json").write_text(
        json.dumps(document, ensure_ascii=False), encoding="utf-8"
    )

    response = client.get("/api/reports/t-20261203/20261203_191500/document/")

    assert response.status_code == 200
    assert json.loads(response.content)["data"]["meta"]["task"] == "助手任务"
