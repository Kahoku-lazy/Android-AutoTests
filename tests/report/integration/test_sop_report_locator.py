from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.test import Client

from backend.apps.task_list import task_runner
from backend.apps.task_list.models import Task
from backend.models.constants import TaskKind, TaskStatus
from backend.shared.auth.jwt_auth import create_access_token

pytestmark = [pytest.mark.integration, pytest.mark.django_db]

_RUN = "20261203_190000"
_STEM = "20261203_190000_sop_bound"
_DOCUMENT = f"{_STEM}.report.json"
_PHANTOM_HTML = f"{_STEM}.html"
_TITLE = "关闭 Govee Home"


class BadGatewayRequest(Exception):
    status_code = 400


BadGatewayRequest.__module__ = "openai"


def _resolved() -> dict:
    executor = {
        "run_name": "exec",
        "system_prompt": "sp",
        "provider": "deepseek",
        "api_key_env": "DEEPSEEK_API_KEY",
        "model_name": "deepseek-flash",
        "base_url": "",
        "tools": [],
    }
    verifier = dict(executor, run_name="ver", system_prompt="vp")
    return {"executor": executor, "verifier": verifier}


def _document() -> dict:
    return {
        "schema": "agent-report/1",
        "meta": {"task": _TITLE, "title": "", "verdict": "通过", "ok": True, "cost_s": 12.5},
        "summary": {
            "tool_calls": 1,
            "failed": 0,
            "screenshots": 0,
            "tokens": {"input": 10, "output": 5, "total": 15},
        },
        "checks": [],
        "media": {},
        "phases": [],
        "steps": [],
        "spans": [],
        "events_digest": {"total": 0, "by_type": {}},
        "final_text": "完成",
    }


@pytest.fixture
def auth_user(db):
    return get_user_model().objects.create_user(username="locator-user", password="x")


@pytest.fixture
def auth_client(auth_user):
    return Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(auth_user.pk)))


@pytest.fixture
def report_root(tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", tmp_path)
    run_dir = tmp_path / _RUN
    run_dir.mkdir(parents=True)
    (run_dir / _DOCUMENT).write_text(json.dumps(_document(), ensure_ascii=False), encoding="utf-8")
    return tmp_path


def _task(owner_id: int) -> Task:
    return Task.objects.create(
        title=_TITLE,
        task_kind=TaskKind.ASSISTANT_SOP,
        orchestration="sop",
        status=TaskStatus.RUNNING,
        device_serial="",
        created_by=str(owner_id),
        result=json.dumps({"workflow_id": 1}),
    )


def _phantom_report_path():
    from engines.backend_bridge.reports import REPORT_ROOT

    return REPORT_ROOT / _RUN / _PHANTOM_HTML


def _patch_failed_run(monkeypatch) -> None:
    monkeypatch.setattr(task_runner, "close_old_connections", lambda: None)
    monkeypatch.setattr(
        task_runner, "_resolve_assistant_sop", lambda _task: (_resolved(), "steps: []")
    )
    monkeypatch.setattr("engines.ae_harness.workflow.sop.load_spec", lambda _path: object())

    async def fake_run_bound_sop(spec, executor, verifier, **kwargs):
        kwargs["on_abort"](_phantom_report_path(), BadGatewayRequest("Error code: 400"), {})
        raise BadGatewayRequest("Error code: 400")

    monkeypatch.setattr(
        "engines.backend_bridge.workflow.bound_sop.run_bound_sop", fake_run_bound_sop
    )


def test_failed_sop_task_reports_the_document_that_exists(
    auth_client, report_root, monkeypatch, auth_user
):
    task = _task(auth_user.id)
    _patch_failed_run(monkeypatch)

    task_runner.run_task_async(task.id)

    task.refresh_from_db()
    payload = json.loads(task.result)
    assert task.status == TaskStatus.FAILED
    assert payload["report_name"] == _DOCUMENT
    assert payload["view_kind"] == "document"

    opened = auth_client.get(f"/api/reports/{_RUN}/{payload['report_name']}/document/?part=meta")
    assert opened.status_code == 200
    assert json.loads(opened.content)["data"]["meta"]["task"] == _TITLE
