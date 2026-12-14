from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.views_drf import AgentReportView
from backend.apps.task_list.models import Task
from backend.models.constants import TaskKind, TaskStatus

pytestmark = [pytest.mark.django_db, pytest.mark.api]

_RUN = "20261203_190000"
_NAME = "20261203_190000_sop_bound.html"


@pytest.fixture
def report_root(tmp_path, monkeypatch):
    root = tmp_path / "reports"
    run_dir = root / _RUN
    run_dir.mkdir(parents=True)
    (run_dir / _NAME).write_text("<html>report</html>", encoding="utf-8")
    (tmp_path / "secret.html").write_text("<html>secret</html>", encoding="utf-8")
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", root)
    return root


def _task(owner) -> Task:
    return Task.objects.create(
        title="SOP 任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(owner.id),
        result=json.dumps({"status": "success", "report_run": _RUN, "report_name": _NAME}),
    )


def _get(run: str, name: str, user=None):
    factory = APIRequestFactory()
    request = factory.get(f"/api/ai/agent-reports/{run}/{name}/")
    if user is not None:
        request.user_id = str(user.id)
        force_authenticate(request, user=user)
    return AgentReportView.as_view()(request, run=run, name=name)


def test_anonymous_read_is_401(report_root):
    response = _get(_RUN, _NAME)
    assert response.status_code == 401


def test_owner_reads_own_report(report_root):
    owner = get_user_model().objects.create_user(username="report-owner", password="x")
    _task(owner)

    response = _get(_RUN, _NAME, user=owner)

    assert response.status_code == 200
    assert "report" in response.data["content"]


def test_path_traversal_run_is_404(report_root):
    owner = get_user_model().objects.create_user(username="report-owner", password="x")
    _task(owner)

    response = _get("..", "secret.html", user=owner)

    assert response.status_code == 404
    assert "content" not in response.data


def test_path_traversal_name_is_404(report_root):
    owner = get_user_model().objects.create_user(username="report-owner", password="x")
    _task(owner)

    response = _get(_RUN, f"../{_NAME}", user=owner)

    assert response.status_code == 404
    assert "content" not in response.data


def test_non_html_suffix_is_404(report_root):
    owner = get_user_model().objects.create_user(username="report-owner", password="x")
    (report_root / _RUN / "record.json").write_text("{}", encoding="utf-8")
    Task.objects.create(
        title="SOP 任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(owner.id),
        result=json.dumps({"status": "success", "report_run": _RUN, "report_name": "record.json"}),
    )

    response = _get(_RUN, "record.json", user=owner)

    assert response.status_code == 404
