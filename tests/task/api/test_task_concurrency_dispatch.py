from __future__ import annotations

import pytest

from backend.apps.task_list import api, task_runner
from backend.models.constants import TaskKind, TaskStatus

pytestmark = [pytest.mark.django_db, pytest.mark.api]


@pytest.fixture(autouse=True)
def _isolate_dispatch_state(monkeypatch):
    monkeypatch.setattr(api, "_reserved_serials", {})


@pytest.fixture
def spawned(monkeypatch):
    ids: list[int] = []
    monkeypatch.setattr(task_runner, "spawn_task_thread", lambda task_id: ids.append(task_id))
    return ids


def _task(serial: str = "") -> api.Task:
    return api.create_task(
        title="并发调度",
        goal="目标",
        task_kind=TaskKind.ASSISTANT_SOP,
        device_serial=serial,
    )


def _status(task) -> str:
    task.refresh_from_db()
    return task.status


def test_global_cap_keeps_fifo_and_backfills_across_devices(
    settings, django_capture_on_commit_callbacks, spawned
):
    settings.TASK_MAX_CONCURRENT = 1
    first = _task("SERIAL-A")
    second = _task("SERIAL-A")
    other = _task("SERIAL-B")

    with django_capture_on_commit_callbacks(execute=True):
        claimed = api.dispatch_device("SERIAL-A")
        blocked = api.dispatch_device("SERIAL-B")

    assert claimed is not None
    assert claimed.id == first.id
    assert blocked is None
    assert _status(first) == TaskStatus.RUNNING
    assert _status(second) == TaskStatus.PENDING
    assert _status(other) == TaskStatus.PENDING
    assert spawned == [first.id]

    with django_capture_on_commit_callbacks(execute=True):
        api.claim_terminal(first.id, status=TaskStatus.COMPLETED, release_device=True)

    assert _status(second) == TaskStatus.RUNNING
    assert _status(other) == TaskStatus.PENDING
    assert spawned[-1] == second.id

    with django_capture_on_commit_callbacks(execute=True):
        api.claim_terminal(second.id, status=TaskStatus.COMPLETED, release_device=True)

    assert _status(other) == TaskStatus.RUNNING
    assert spawned[-1] == other.id


def test_unbound_pending_task_backfills_when_capacity_frees(
    settings, django_capture_on_commit_callbacks, spawned
):
    settings.TASK_MAX_CONCURRENT = 0
    device_task = _task("SERIAL-C")
    material = _task()

    with django_capture_on_commit_callbacks(execute=True):
        claimed = api.dispatch_device("SERIAL-C")
        blocked = api.dispatch_case_authoring(material)

    assert claimed is not None
    assert blocked is None
    assert _status(device_task) == TaskStatus.RUNNING
    assert _status(material) == TaskStatus.PENDING

    with django_capture_on_commit_callbacks(execute=True):
        api.claim_terminal(device_task.id, status=TaskStatus.COMPLETED, release_device=True)

    assert _status(material) == TaskStatus.RUNNING
    assert spawned[-1] == material.id


def test_cancelled_device_keeps_queued_task_until_reservation_released(
    settings, django_capture_on_commit_callbacks, spawned
):
    settings.TASK_MAX_CONCURRENT = 2
    cancelling = _task("SERIAL-D")
    queued = _task("SERIAL-D")
    peer = _task("SERIAL-E")

    with django_capture_on_commit_callbacks(execute=True):
        api.dispatch_device("SERIAL-D")
        api.dispatch_device("SERIAL-E")

    api.finalize_task(cancelling, status=TaskStatus.CANCELLED, release_device=False)

    with django_capture_on_commit_callbacks(execute=True):
        api.claim_terminal(peer.id, status=TaskStatus.COMPLETED, release_device=True)

    assert _status(queued) == TaskStatus.PENDING

    with django_capture_on_commit_callbacks(execute=True):
        api.release_device_reservation(cancelling.id, "SERIAL-D")
        api.dispatch_pending_tasks()

    assert _status(queued) == TaskStatus.RUNNING
    assert spawned[-1] == queued.id
