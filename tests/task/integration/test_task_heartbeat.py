from datetime import timedelta

import pytest

from django.utils import timezone

from backend.apps.task_list import api
from backend.apps.task_list.models import Task
from backend.models.constants import TaskStatus

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


def test_freshly_started_task_is_not_swept_as_stale():
    task = api.create_task(title="心跳竞态", goal="回归：刚领取的任务不应被判 process_lost")
    api.start_task(task)

    assert api.sweep_stale_tasks() == 0

    task.refresh_from_db()
    assert task.status == TaskStatus.RUNNING
    assert task.heartbeat_at is not None


def test_stale_running_task_is_reaped():
    task = api.create_task(title="心跳超时", goal="回归：心跳过期仍要被收口")
    api.start_task(task)
    Task.objects.filter(pk=task.pk).update(
        heartbeat_at=timezone.now() - timedelta(seconds=api.SWEEP_STALE_SECONDS + 5)
    )

    assert api.sweep_stale_tasks() == 1

    task.refresh_from_db()
    assert task.status == TaskStatus.INTERRUPTED
