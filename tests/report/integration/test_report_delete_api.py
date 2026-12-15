from __future__ import annotations

import json
import shutil

from pathlib import Path

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AIAssistantMessage, AIAssistantThread
from backend.apps.report_generator.report_inventory import build_report_inventory
from backend.apps.report_generator.views import ReportDocumentView
from backend.apps.task_list.models import Task
from backend.apps.task_list.views_report_cleanup import (
    ReportClearAPIView,
    ReportDeleteAPIView,
)
from backend.models.constants import TaskKind, TaskStatus

pytestmark = [pytest.mark.integration, pytest.mark.django_db]

_RUN = "20261203_190000"
_STEM = "20261203_190000_sop_bound"
_NAME = f"{_STEM}.report.json"
_MEDIA = f"{_STEM}.report.media"


def _document() -> dict:
    return {
        "schema": "agent-report/1",
        "meta": {"task": "登录并下单", "title": "", "verdict": "通过", "ok": True},
        "summary": {"tool_calls": 0, "failed": 0, "screenshots": 0, "tokens": {"total": 0}},
        "checks": [],
        "media": {"dir": _MEDIA},
        "phases": [],
        "steps": [],
        "spans": [],
        "events_digest": {"total": 0, "by_type": {}},
    }


def _make_report(root, run: str = _RUN, name: str = _NAME) -> None:
    stem = name[: -len(".report.json")]
    run_dir = root / run
    media_dir = run_dir / f"{stem}.report.media"
    media_dir.mkdir(parents=True, exist_ok=True)
    (media_dir / "shot.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (run_dir / f"{stem}.jsonl").write_text('{"event":"reply_start"}\n', encoding="utf-8")
    document = _document()
    document["media"]["dir"] = media_dir.name
    (run_dir / name).write_text(json.dumps(document), encoding="utf-8")


@pytest.fixture
def report_root(tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", tmp_path)
    _make_report(tmp_path)
    return tmp_path


@pytest.fixture
def owner(db):
    return get_user_model().objects.create_user(username="report-owner", password="x")


@pytest.fixture
def sop_task(owner):
    return Task.objects.create(
        title="登录并下单",
        orchestration="sop",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(owner.pk),
        result=json.dumps(
            {"status": "success", "report_run": _RUN, "report_name": _NAME},
            ensure_ascii=False,
        ),
    )


def _post(view, path: str, payload: dict, user, **kwargs):
    request = APIRequestFactory().post(path, payload, format="json")
    request.user_id = str(user.pk)
    force_authenticate(request, user=user)
    return view.as_view()(request, **kwargs)


def _get(view, path: str, user, **kwargs):
    request = APIRequestFactory().get(path)
    request.user_id = str(user.pk)
    force_authenticate(request, user=user)
    return view.as_view()(request, **kwargs)


def _item(task_id: int | None = None) -> dict:
    item = {"source": "sop", "run": _RUN, "name": _NAME}
    if task_id is not None:
        item["task_id"] = task_id
    return item


def _locator(task: Task) -> dict:
    task.refresh_from_db()
    return json.loads(task.result or "{}")


def test_delete_sop_report_removes_artifacts_and_locator(owner, sop_task, report_root):
    response = _post(
        ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item(sop_task.id)]}, owner
    )

    assert response.status_code == 200
    assert response.data == {"deleted": 1, "failed": 0}
    run_dir = report_root / _RUN
    assert not (run_dir / _NAME).exists()
    assert not (run_dir / _MEDIA).exists()
    assert not run_dir.exists()
    assert Task.objects.filter(pk=sop_task.id).exists()
    payload = _locator(sop_task)
    assert "report_run" not in payload
    assert "report_name" not in payload

    document = _get(
        ReportDocumentView,
        f"/api/reports/{_RUN}/{_NAME}/document/",
        owner,
        run=_RUN,
        name=_NAME,
    )
    assert document.status_code == 404


def test_delete_works_without_client_task_id(owner, sop_task, report_root):
    response = _post(ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item()]}, owner)

    assert response.data == {"deleted": 1, "failed": 0}
    assert "report_run" not in _locator(sop_task)


def test_forged_task_id_does_not_create_a_ghost_row(owner, sop_task, report_root):
    other = Task.objects.create(
        title="无关任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(owner.pk),
        result=json.dumps({"status": "success"}),
    )

    response = _post(
        ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item(other.id)]}, owner
    )

    assert response.data == {"deleted": 1, "failed": 0}
    assert not (report_root / _RUN).exists()
    assert "report_run" not in _locator(sop_task)
    assert "report_run" not in _locator(other)


def test_delete_rejects_locator_without_owner(owner, report_root):
    response = _post(ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item()]}, owner)

    assert response.data == {"deleted": 0, "failed": 1}
    assert (report_root / _RUN / _NAME).exists()


def test_delete_rejects_running_task(owner, sop_task, report_root):
    sop_task.status = TaskStatus.RUNNING
    sop_task.save(update_fields=["status"])

    response = _post(ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item()]}, owner)

    assert response.data == {"deleted": 0, "failed": 1}
    assert (report_root / _RUN / _NAME).exists()
    assert _locator(sop_task).get("report_run") == _RUN


def test_second_delete_is_rejected(owner, sop_task, report_root):
    first = _post(ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item()]}, owner)
    second = _post(ReportDeleteAPIView, "/api/reports/delete/", {"items": [_item()]}, owner)

    assert first.data == {"deleted": 1, "failed": 0}
    assert second.data == {"deleted": 0, "failed": 1}


def test_delete_agent_report_uses_message_ownership(owner, tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.ASSISTANT_LOG_ROOT", tmp_path)
    thread = AIAssistantThread.objects.create(thread_id="thread-1", assistant_id="assistant-1")
    message = AIAssistantMessage.objects.create(
        thread=thread, role=AIAssistantMessage.ROLE_ASSISTANT, content="done", report_id="report-1"
    )
    folder = tmp_path / "assistant-1" / "thread-1" / "report-1"
    folder.mkdir(parents=True)
    (folder / "report-1.report.json").write_text("{}", encoding="utf-8")

    response = _post(
        ReportDeleteAPIView,
        "/api/reports/delete/",
        {"items": [{"source": "agent", "thread_id": "thread-1", "report_id": "report-1"}]},
        owner,
    )

    assert response.data == {"deleted": 1, "failed": 0}
    assert not folder.exists()
    message.refresh_from_db()
    assert message.report_id == ""
    assert AIAssistantMessage.objects.filter(pk=message.id).exists()


def test_clear_reports_clears_ledger_when_artifacts_are_already_gone(owner, tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", tmp_path)
    monkeypatch.setattr("engines.backend_bridge.reports.ASSISTANT_LOG_ROOT", tmp_path)
    thread = AIAssistantThread.objects.create(
        thread_id="thread-1", assistant_id="assistant-1", user_id=str(owner.pk)
    )
    message = AIAssistantMessage.objects.create(
        thread=thread, role=AIAssistantMessage.ROLE_ASSISTANT, content="done", report_id="report-1"
    )
    assert build_report_inventory(str(owner.pk))["total"] == 1

    response = _post(ReportClearAPIView, "/api/reports/clear/", {}, owner)

    assert response.data == {"deleted": 1, "failed": 0}
    message.refresh_from_db()
    assert message.report_id == ""
    assert AIAssistantMessage.objects.filter(pk=message.id).exists()
    assert build_report_inventory(str(owner.pk)) == {
        "summary": {"total_reports": 0, "sop_reports": 0, "agent_reports": 0},
        "total": 0,
        "items": [],
    }


def test_clear_reports_empties_artifacts_and_locators(owner, sop_task, report_root):
    response = _post(ReportClearAPIView, "/api/reports/clear/", {}, owner)

    assert response.status_code == 200
    assert response.data == {"deleted": 1, "failed": 0}
    assert not (report_root / _RUN).exists()
    assert Task.objects.filter(pk=sop_task.id).exists()
    assert "report_run" not in _locator(sop_task)


def test_clear_skips_non_run_directory(owner, sop_task, report_root):
    stray = report_root / "keep-me"
    stray.mkdir()
    (stray / "note.txt").write_text("keep", encoding="utf-8")

    response = _post(ReportClearAPIView, "/api/reports/clear/", {}, owner)

    assert response.data["deleted"] == 1
    assert stray.exists()
    assert (stray / "note.txt").exists()


def test_clear_keeps_locator_when_removal_fails(owner, sop_task, report_root, monkeypatch):
    from engines.backend_bridge.reports import artifacts

    target = (report_root / _RUN).resolve()
    original = shutil.rmtree

    def _guarded(path, *args, **kwargs):
        if str(path).startswith(str(target)):
            raise OSError("busy")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(artifacts.shutil, "rmtree", _guarded)

    response = _post(ReportClearAPIView, "/api/reports/clear/", {}, owner)

    assert response.data == {"deleted": 0, "failed": 1}
    assert _locator(sop_task).get("report_run") == _RUN
    assert (report_root / _RUN).exists()


def test_clear_counts_orphan_cleanup_failure(owner, report_root, monkeypatch):
    from engines.backend_bridge.reports import artifacts

    monkeypatch.setattr(
        "engines.backend_bridge.reports.ASSISTANT_LOG_ROOT", report_root / "assistants"
    )
    orphan = (report_root / "20261204_090000").resolve()
    orphan.mkdir()
    (orphan / "orphan.report.json").write_text("{}", encoding="utf-8")
    original = shutil.rmtree

    def _guarded(path, *args, **kwargs):
        if Path(path).resolve() == orphan:
            raise OSError("busy")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(artifacts.shutil, "rmtree", _guarded)

    response = _post(ReportClearAPIView, "/api/reports/clear/", {}, owner)

    assert response.data == {"deleted": 0, "failed": 1}
    assert orphan.exists()


def test_delete_rejects_empty_or_oversized_items(owner):
    empty = _post(ReportDeleteAPIView, "/api/reports/delete/", {"items": []}, owner)
    oversized = _post(
        ReportDeleteAPIView,
        "/api/reports/delete/",
        {
            "items": [
                {"source": "sop", "run": f"r{index}", "name": "x.report.json"}
                for index in range(201)
            ]
        },
        owner,
    )

    assert empty.status_code == 400
    assert oversized.status_code == 400
