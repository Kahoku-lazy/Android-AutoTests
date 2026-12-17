from __future__ import annotations

import json

import pytest

from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AISopWorkflow
from backend.apps.task_list import api
from backend.apps.task_list.models import Task
from backend.apps.task_list.views import AgentTaskListAPIView
from backend.models.constants import TaskKind

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _list_tasks(user) -> list[dict]:
    request = APIRequestFactory().get("/api/tasks/")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    response = AgentTaskListAPIView.as_view()(request)
    assert response.status_code == 200
    return response.data["tasks"]


def _list_response(user, params=None):
    request = APIRequestFactory().get("/api/tasks/", params or {})
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return AgentTaskListAPIView.as_view()(request)


def test_task_row_reports_creator_account_name():
    user = get_user_model().objects.create_user(
        username="Kahoku", password="pass", is_superuser=True, is_staff=True
    )
    task = api.create_task(
        title="创建人回读",
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        created_by=str(user.id),
        release_version=3,
    )

    rows = _list_tasks(user)
    row = next(item for item in rows if item["id"] == task.id)
    assert row["created_by"] == str(user.id)
    assert row["created_by_name"] == "Kahoku"
    assert row["release_version"] == 3
    assert Task.objects.get(pk=task.id).created_by == str(user.id)

    task.created_by = ""
    row = api.serialize_agent_task_row(task, created_by_name="")
    assert row["created_by"] == ""
    assert row["created_by_name"] == ""

    task.created_by = "not-a-user"
    row = api.serialize_agent_task_row(task, created_by_name="")
    assert row["created_by"] == "not-a-user"
    assert row["created_by_name"] == ""


def test_task_list_query_budget_and_exact_workflow_filter():
    user = get_user_model().objects.create_user(username="list-budget", password="x")
    workflow = AISopWorkflow.objects.create(name="ui-flow")
    other = AISopWorkflow.objects.create(name="other-flow")
    for index in range(12):
        task = api.create_task(
            title=f"case-{index}",
            goal="目标",
            task_kind=TaskKind.ASSISTANT_SOP,
            created_by=str(user.id),
            workflow_id=workflow.id,
        )
        api.save_task_run_payload(task, {"workflow_id": workflow.id})
        api.add_task_attachment(
            task,
            kind="config",
            filename=f"case-{index}.yaml",
            body="steps: []",
            sort_order=0,
        )
    decoy = api.create_task(
        title="decoy",
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        created_by=str(user.id),
        workflow_id=other.id,
    )
    api.save_task_run_payload(decoy, {"workflow_id": other.id})

    with CaptureQueriesContext(connection) as ctx:
        response = _list_response(user, {"workflow_id": str(workflow.id)})

    assert response.status_code == 200
    rows = response.data["tasks"]
    assert len(rows) == 12
    assert {row["workflow_ref"] for row in rows} == {workflow.id}
    assert {row["workflow_name"] for row in rows} == {workflow.name}
    assert decoy.id not in {row["id"] for row in rows}
    assert len(ctx.captured_queries) <= 5


def test_task_list_invalid_workflow_filter_returns_empty_list():
    user = get_user_model().objects.create_user(username="list-invalid", password="x")
    api.create_task(
        title="case",
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        created_by=str(user.id),
        workflow_id=1,
    )

    response = _list_response(user, {"workflow_id": "not-a-number"})

    assert response.status_code == 200
    assert response.data["tasks"] == []


def test_task_list_returns_unfiltered_stats_with_filtered_tasks():
    user = get_user_model().objects.create_user(username="list-stats", password="x")
    workflow = AISopWorkflow.objects.create(name="stats-flow")
    other = AISopWorkflow.objects.create(name="stats-other")
    for index, item in enumerate((workflow, workflow, other)):
        task = api.create_task(
            title=f"stats-{index}",
            goal="目标",
            task_kind=TaskKind.ASSISTANT_SOP,
            created_by=str(user.id),
            workflow_id=item.id,
        )
        api.save_task_run_payload(task, {"workflow_id": item.id})
    api.create_task(
        title="other-user",
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        created_by="another-user",
        workflow_id=workflow.id,
    )

    response = _list_response(user, {"workflow_id": str(workflow.id)})

    assert response.status_code == 200
    assert len(response.data["tasks"]) == 2
    assert response.data["stats"]["total"] == 3
    assert response.data["stats"]["pending"] == 3
    assert response.data["stats"]["running"] == 0


def test_task_rerun_repairs_missing_workflow_id():
    user = get_user_model().objects.create_user(username="list-rerun", password="x")
    workflow = AISopWorkflow.objects.create(name="legacy-flow")
    task = api.create_task(
        title="legacy",
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        created_by=str(user.id),
    )
    api.save_task_run_payload(task, {"workflow_id": workflow.id})

    rerun = api.rerun_task(task)

    assert rerun.workflow_id == workflow.id
    assert json.loads(rerun.result)["workflow_id"] == workflow.id
