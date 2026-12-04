from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AIAssistant, AIAssistantMessage, AIAssistantThread
from backend.apps.ai_assistant.views_drf import AssistantThreadLogView

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _thread(status: str, user) -> AIAssistantThread:
    AIAssistant.objects.create(
        assistant_id="20261116_K3M",
        display_name="小助",
        marker="teal",
        release_state="published",
    )
    return AIAssistantThread.objects.create(
        thread_id="lane1",
        assistant_id="20261116_K3M",
        status=status,
        user_id=str(user.id),
    )


def _user(tag: str):
    return get_user_model().objects.create_user(username=f"log-user-{tag}", password="pass")


def call(thread_id: str, report_id: str = "", ticket: str = "", user=None):
    if user is None:
        user = _user(f"{thread_id}-{report_id or 'list'}-{ticket[:6] or 'none'}")
    factory = APIRequestFactory()
    request = factory.get("/api/ai/assistants/threads/x/logs/", {"ticket": ticket})
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return AssistantThreadLogView.as_view()(request, thread_id=thread_id, report_id=report_id)


def test_unknown_report_is_404():
    user = _user("unknown")
    thread = _thread(AIAssistantThread.STATUS_DONE, user)
    response = call(thread.thread_id, "../secret", user=user)
    assert response.status_code == 404
    assert "logs" not in str(response.data)


def test_bad_report_id_keeps_ticket_usable(tmp_path, monkeypatch):
    from backend.apps.ai_assistant.services import assistant_threads
    from backend.apps.ai_assistant.services.log_ticket import issue_log_ticket

    user = _user("bad-report")
    thread = _thread(AIAssistantThread.STATUS_DONE, user)
    root = tmp_path / thread.assistant_id / thread.thread_id
    folder = root / "20261116_180000"
    folder.mkdir(parents=True)
    (folder / "report.html").write_text("<html></html>", encoding="utf-8")
    monkeypatch.setattr(assistant_threads, "thread_log_dir", lambda *_: root)
    ticket = issue_log_ticket(thread.thread_id, "20261116_180000")
    assert call(thread.thread_id, "../secret", ticket, user=user).status_code == 404
    assert call(thread.thread_id, "20261116_180000", ticket, user=user).status_code == 200


def test_running_report_is_409():
    user = _user("running-report")
    thread = _thread(AIAssistantThread.STATUS_RUNNING, user)
    response = call(thread.thread_id, "20261116_180000", user=user)
    assert response.status_code == 409


def test_log_rows_carry_local_time():
    user = _user("rows")
    thread = _thread(AIAssistantThread.STATUS_DONE, user)
    message = thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="跑完了",
        report_id="20261116_180000",
    )
    response = call(thread.thread_id, user=user)
    assert response.status_code == 200
    row = response.data[0]
    assert row["created_at"].endswith("+08:00")
    assert row["created_at"].startswith(message.created_at.strftime("%Y-%m-%dT%H:%M"))


def test_running_log_row_has_no_time():
    user = _user("running-row")
    thread = _thread(AIAssistantThread.STATUS_RUNNING, user)
    response = call(thread.thread_id, user=user)
    assert response.status_code == 200
    assert response.data[-1] == {
        "report_id": "",
        "summary": "还在写",
        "created_at": "",
        "writing": True,
    }


def test_foreign_user_cannot_list_logs():
    owner = _user("log-owner-b")
    other = _user("log-other")
    thread = _thread(AIAssistantThread.STATUS_DONE, owner)
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="跑完了",
        report_id="20261116_180000",
    )
    assert call(thread.thread_id, user=other).status_code == 404
    assert call(thread.thread_id, user=owner).status_code == 200
