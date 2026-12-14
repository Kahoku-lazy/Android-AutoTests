from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.test import Client

from backend.apps.ai_assistant.models import AIAssistant, AIAssistantMessage, AIAssistantThread
from backend.apps.task_list.models import Task
from backend.models.constants import TaskKind, TaskStatus
from backend.shared.auth.jwt_auth import create_access_token

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


@pytest.fixture
def auth_user(db):
    return get_user_model().objects.create_user(username="report-user", password="x")


@pytest.fixture
def auth_client(auth_user):
    return Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(auth_user.pk)))


def _seed_one_report_of_each_source(owner_id: int):
    Task.objects.create(
        title="SOP 任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(owner_id),
        result=json.dumps(
            {
                "status": "success",
                "report_run": "20261118_102159",
                "report_name": "20261118_102159_sop_bound.html",
            }
        ),
    )
    AIAssistant.objects.create(
        assistant_id="20261116_8PD",
        display_name="涂鸦小助手",
        marker="#7C6F83",
    )
    thread = AIAssistantThread.objects.create(
        thread_id="53c17538d163aeb4",
        assistant_id="20261116_8PD",
        status=AIAssistantThread.STATUS_DONE,
        user_id=str(owner_id),
    )
    AIAssistantMessage.objects.create(
        thread=thread,
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="已完成回到桌面",
        report_id="20261116_180702",
    )


def test_list_returns_standard_envelope_with_report_payload(auth_client, auth_user):
    _seed_one_report_of_each_source(auth_user.id)

    response = auth_client.get("/api/reports/")

    assert response.status_code == 200
    body = json.loads(response.content)
    assert set(body) == {"status", "data"}
    assert body["status"] is True
    data = body["data"]
    assert set(data) == {"summary", "total", "items"}
    assert data["summary"] == {"total_reports": 2, "sop_reports": 1, "agent_reports": 1}
    assert data["total"] == 2
    assert {item["source"] for item in data["items"]} == {"sop", "agent"}
    sop_row = next(item for item in data["items"] if item["source"] == "sop")
    agent_row = next(item for item in data["items"] if item["source"] == "agent")
    assert sop_row["verdict"] == "pass"
    assert "verdict" not in agent_row
    assert "trend" not in data
    assert "runs" not in data


def test_list_empty_for_user_without_reports(auth_client):
    response = auth_client.get("/api/reports/")

    assert response.status_code == 200
    data = json.loads(response.content)["data"]
    assert data == {
        "summary": {"total_reports": 0, "sop_reports": 0, "agent_reports": 0},
        "total": 0,
        "items": [],
    }


def test_unauthenticated_request_is_rejected(db):
    response = Client().get("/api/reports/")

    assert response.status_code == 401


@pytest.mark.parametrize(
    "path",
    [
        "/api/reports/cases/",
        "/api/reports/run/123/",
        "/api/reports/legacy.csv/",
        "/api/reports/legacy.csv/content/",
    ],
)
def test_retired_endpoints_return_404(auth_client, path):
    response = auth_client.get(path)

    assert response.status_code == 404


def test_failed_task_with_report_locator_is_listed(auth_client, auth_user):
    task = Task.objects.create(
        title="运行中断任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.FAILED,
        created_by=str(auth_user.id),
        result=json.dumps(
            {
                "status": "fail",
                "failure_kind": "provider",
                "reason": "模型拒绝（400）",
                "report_run": "20261125_170751",
                "report_name": "20261125_170751_sop_bound.html",
            }
        ),
    )

    response = auth_client.get("/api/reports/")

    assert response.status_code == 200
    items = json.loads(response.content)["data"]["items"]
    row = next(item for item in items if item.get("task_id") == task.id)
    assert row["source"] == "sop"
    assert row["report_run"] == "20261125_170751"
    assert row["report_name"] == "20261125_170751_sop_bound.html"
    assert row["view_kind"] == "legacy_html"


def test_report_rows_carry_view_kind(auth_client, auth_user):
    _seed_one_report_of_each_source(auth_user.id)
    Task.objects.create(
        title="文档报告任务",
        task_kind=TaskKind.ASSISTANT_SOP,
        status=TaskStatus.COMPLETED,
        created_by=str(auth_user.id),
        result=json.dumps(
            {
                "status": "success",
                "report_run": "20261203_190000",
                "report_name": "20261203_190000_sop_bound.report.json",
            }
        ),
    )

    items = json.loads(auth_client.get("/api/reports/").content)["data"]["items"]

    document_row = next(
        item for item in items if item.get("report_name", "").endswith(".report.json")
    )
    legacy_row = next(item for item in items if item.get("report_name", "").endswith(".html"))
    agent_row = next(item for item in items if item["source"] == "agent")
    assert document_row["view_kind"] == "document"
    assert legacy_row["view_kind"] == "legacy_html"
    assert agent_row["view_kind"] == "legacy_html"


def test_sop_row_verdict_follows_task_status(auth_client, auth_user):
    for index, status in enumerate((TaskStatus.COMPLETED, TaskStatus.FAILED), start=1):
        Task.objects.create(
            title=f"SOP 任务 {index}",
            task_kind=TaskKind.ASSISTANT_SOP,
            status=status,
            created_by=str(auth_user.id),
            result=json.dumps(
                {
                    "status": "success" if status == TaskStatus.COMPLETED else "fail",
                    "report_run": f"20261120_10{index}000",
                    "report_name": f"20261120_10{index}000_sop_bound.report.json",
                }
            ),
        )

    response = auth_client.get("/api/reports/")

    items = json.loads(response.content)["data"]["items"]
    assert {item["verdict"] for item in items} == {"pass", "fail"}
