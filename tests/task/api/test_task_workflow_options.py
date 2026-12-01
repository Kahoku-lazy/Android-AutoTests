from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AISopWorkflow, AssistantRelease
from backend.apps.task_list.views import WorkflowOptionsAPIView

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _user():
    return get_user_model().objects.create_user(username="options-user", password="pass")


def _call(user=None):
    factory = APIRequestFactory()
    request = factory.get("/api/tasks/workflow-options/")
    if user is not None:
        request.user_id = str(user.id)
        force_authenticate(request, user=user)
    return WorkflowOptionsAPIView.as_view()(request)


def test_anonymous_is_401():
    response = _call()

    assert response.status_code == 401


def test_only_published_workflows_are_returned():
    published = AISopWorkflow.objects.create(
        name="已发布",
        kind="ui_automation",
        orchestration="sop",
        release_state="published",
    )
    AISopWorkflow.objects.create(
        name="草稿",
        kind="ui_automation",
        orchestration="sop",
        release_state="draft",
    )
    AssistantRelease.objects.create(
        target_kind="workflow",
        target_id=str(published.id),
        version=1,
        payload={},
    )
    AssistantRelease.objects.create(
        target_kind="workflow",
        target_id=str(published.id),
        version=2,
        payload={},
    )

    response = _call(_user())

    assert response.status_code == 200
    rows = response.data["workflows"]
    assert [row["name"] for row in rows] == ["已发布"]
    assert rows[0]["id"] == published.id
    assert rows[0]["kind"] == "ui_automation"
    assert rows[0]["orchestration"] == "sop"
    assert rows[0]["release_version"] == 2
