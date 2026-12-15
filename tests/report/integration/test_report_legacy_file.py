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
_NAME = "20261203_190000_sop_bound.html"


@pytest.fixture
def report_root(tmp_path, monkeypatch):
    monkeypatch.setattr("engines.backend_bridge.reports.REPORT_ROOT", tmp_path)
    run_dir = tmp_path / _RUN
    run_dir.mkdir(parents=True)
    (run_dir / _NAME).write_text("<html>legacy report</html>", encoding="utf-8")
    (run_dir / "record.json").write_text("{}", encoding="utf-8")
    (tmp_path / "secret.html").write_text("<html>secret</html>", encoding="utf-8")
    return tmp_path


def _task(owner, report_name: str = _NAME) -> Task:
    return Task.objects.create(
        title="SOP 任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(owner.id),
        result=json.dumps({"status": "success", "report_run": _RUN, "report_name": report_name}),
    )


def _client(user) -> Client:
    return Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(user.pk)))


def test_owner_reads_legacy_report(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    _task(owner)

    response = _client(owner).get(f"/api/reports/{_RUN}/{_NAME}/file/")

    assert response.status_code == 200
    assert "legacy report" in response.json()["data"]["content"]


def test_other_user_cannot_read_legacy_report(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    stranger = get_user_model().objects.create_user(username="legacy-stranger", password="x")
    _task(owner)

    response = _client(stranger).get(f"/api/reports/{_RUN}/{_NAME}/file/")

    assert response.status_code == 404


def test_anonymous_cannot_read_legacy_report(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    _task(owner)

    response = Client().get(f"/api/reports/{_RUN}/{_NAME}/file/")

    assert response.status_code == 401


def test_traversal_run_is_404(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    _task(owner)

    response = _client(owner).get("/api/reports/../secret.html/file/")

    assert response.status_code == 404


def test_traversal_name_is_404(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    _task(owner)
    name = f"..%2F{_NAME}"

    response = _client(owner).get(f"/api/reports/{_RUN}/{name}/file/")

    assert response.status_code == 404


def test_non_html_file_is_404(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    _task(owner, report_name="record.json")

    response = _client(owner).get(f"/api/reports/{_RUN}/record.json/file/")

    assert response.status_code == 404


def test_non_utf8_legacy_file_is_404(report_root):
    owner = get_user_model().objects.create_user(username="legacy-owner", password="x")
    _task(owner)
    (report_root / _RUN / _NAME).write_bytes(b"\xff\xfe<html>bad</html>")

    response = _client(owner).get(f"/api/reports/{_RUN}/{_NAME}/file/")

    assert response.status_code == 404
    assert b"content" not in response.content
