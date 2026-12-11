from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.task_list import api
from backend.apps.task_list.models import Task
from backend.apps.task_list.views import AgentTaskBulkDeleteAPIView
from backend.models.constants import TaskKind

pytestmark = [pytest.mark.api, pytest.mark.django_db]


def _post(payload: dict, user):
    request = APIRequestFactory().post("/api/tasks/delete/", payload, format="json")
    request.user_id = str(user.pk)
    force_authenticate(request, user=user)
    return AgentTaskBulkDeleteAPIView.as_view()(request)


@pytest.fixture
def owner(db):
    return get_user_model().objects.create_user(username="bulk-owner", password="x")


@pytest.fixture
def stranger(db):
    return get_user_model().objects.create_user(username="bulk-stranger", password="x")


def _task(user, title: str) -> Task:
    return api.create_task(
        title=title,
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        created_by=str(user.pk),
    )


def test_bulk_delete_tasks_removes_rows_and_counts_failures(owner):
    first = _task(owner, "任务一")
    second = _task(owner, "任务二")

    response = _post({"ids": [first.id, second.id, 999_999]}, owner)

    assert response.status_code == 200
    assert response.data == {"deleted": 2, "failed": 1}
    assert not Task.objects.filter(id__in=[first.id, second.id]).exists()
    assert not Task.objects.filter(pk=999_999).exists()


def test_bulk_delete_is_scoped_to_visible_tasks(owner, stranger):
    mine = _task(owner, "我的任务")
    others = _task(stranger, "他人任务")

    response = _post({"ids": [mine.id, others.id]}, owner)

    assert response.data == {"deleted": 1, "failed": 1}
    assert not Task.objects.filter(pk=mine.id).exists()
    assert Task.objects.filter(pk=others.id).exists()


def test_bulk_delete_dedupes_ids(owner):
    task = _task(owner, "任务三")

    response = _post({"ids": [task.id, task.id, task.id]}, owner)

    assert response.data == {"deleted": 1, "failed": 0}


def test_bulk_delete_rejects_non_positive_integer_ids(owner):
    task = _task(owner, "任务四")

    for bad in ({"ids": [task.id, "abc"]}, {"ids": [task.id, True]}, {"ids": [task.id, 2.9]}):
        response = _post(bad, owner)
        assert response.status_code == 400

    assert Task.objects.filter(pk=task.id).exists()


def test_bulk_delete_rejects_empty_and_oversized(owner):
    empty = _post({"ids": []}, owner)
    oversized = _post({"ids": list(range(1, 202))}, owner)

    assert empty.status_code == 400
    assert oversized.status_code == 400
    assert Task.objects.count() == 0
