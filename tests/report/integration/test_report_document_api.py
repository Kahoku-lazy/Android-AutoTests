from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.test import Client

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
def auth_user(db):
    return get_user_model().objects.create_user(username="doc-user", password="x")


@pytest.fixture
def auth_client(auth_user):
    return Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(auth_user.pk)))


@pytest.fixture
def report_root(tmp_path, monkeypatch, auth_user):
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
        orchestration="sop",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(auth_user.id),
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
    assert body["case"]["task_title"] == "登录并下单"
    assert body["case"]["orchestration"] == "sop"
    assert "phases" not in body


def test_document_report_and_trace_parts(auth_client, report_root):
    report = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=report"))
    trace = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=trace"))
    raw = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=raw"))

    assert report["phases"][0]["name"] == "登录"
    assert report["steps"][0]["tool"] == "adb_tap"
    assert "phases" not in trace
    assert trace["spans"][0]["name"] == "adb_tap"
    assert raw == {"document": _NAME, "record": f"{_STEM}.jsonl"}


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


def test_cancelled_task_report_visible_to_owner_only(auth_client, report_root):
    from backend.models.constants import TaskStatus

    run = "20261203_200000"
    stem = f"{run}_sop_bound"
    name = f"{stem}.report.json"
    run_dir = report_root / run
    run_dir.mkdir(parents=True)
    (run_dir / name).write_text(
        json.dumps(
            {
                "schema": "agent-report/1",
                "meta": {"task": "取消的运行", "title": "", "verdict": "通过", "ok": True},
                "summary": {"tool_calls": 1, "failed": 0, "screenshots": 0, "tokens": {"total": 0}},
                "checks": [],
                "media": {"dir": f"{stem}.media"},
                "phases": [],
                "steps": [],
                "spans": [],
                "events_digest": {"total": 0, "by_type": {}},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    owner = get_user_model().objects.create_user(username="cancel-owner", password="x")
    Task.objects.create(
        title="取消的运行",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.CANCELLED,
        created_by=str(owner.pk),
        result=json.dumps({"status": "cancelled", "report_run": run, "report_name": name}),
    )
    owner_client = Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(owner.pk)))

    owned = owner_client.get(f"/api/reports/{run}/{name}/document/?part=meta")
    stranger = auth_client.get(f"/api/reports/{run}/{name}/document/?part=meta")
    meta = owner_client.get(f"/api/reports/{run}/{name}/document/?part=report")

    assert owned.status_code == 200
    assert owned.json()["data"]["case"]["task_title"] == "取消的运行"
    assert meta.status_code == 200
    assert stranger.status_code == 404


def test_report_access_skips_full_inventory(auth_client, report_root, monkeypatch):
    def fail_inventory(*args, **kwargs):
        raise AssertionError("report access must not build the full inventory")

    monkeypatch.setattr(
        "backend.apps.report_generator.report_inventory.build_report_inventory",
        fail_inventory,
    )
    meta = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/")
    report = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/?part=report")
    media = auth_client.get(f"/api/reports/{_RUN}/{_NAME}/media/shot.png/")

    assert meta.status_code == 200
    assert report.status_code == 200
    assert media.status_code == 200
    assert _data(meta)["case"]["task_title"] == "登录并下单"


def test_report_document_cache_invalidates_on_file_change(auth_client, report_root):
    first = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/"))
    path = report_root / _RUN / _NAME
    document = json.loads(path.read_text(encoding="utf-8"))
    document["meta"]["title"] = "更新后的报告标题"
    document["meta"]["task"] = "更新后的任务标题"
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

    second = _data(auth_client.get(f"/api/reports/{_RUN}/{_NAME}/document/"))

    assert first["meta"]["title"] == ""
    assert second["meta"]["title"] == "更新后的报告标题"
    assert second["meta"]["task"] == "更新后的任务标题"
