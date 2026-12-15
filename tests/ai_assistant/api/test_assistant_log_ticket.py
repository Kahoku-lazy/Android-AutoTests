from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AIAssistant, AIAssistantThread
from backend.apps.ai_assistant.services import log_ticket
from backend.apps.ai_assistant.views_drf import AssistantThreadLogView

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _user(username: str = "ticket-user"):
    return get_user_model().objects.create_user(username=username, password="pass")


def _thread(owner="") -> AIAssistantThread:
    AIAssistant.objects.create(
        assistant_id="20261116_K3M",
        display_name="小助",
        marker="teal",
        release_state="published",
    )
    return AIAssistantThread.objects.create(
        thread_id="lane-ticket",
        assistant_id="20261116_K3M",
        status=AIAssistantThread.STATUS_DONE,
        user_id=str(owner or ""),
    )


def _issue(thread: AIAssistantThread, user=None, report_id: str = "20261116_180000"):
    factory = APIRequestFactory()
    request = factory.post(f"/api/ai/assistants/threads/{thread.thread_id}/logs/{report_id}/")
    if user is not None:
        request.user_id = str(user.id)
        force_authenticate(request, user=user)
    return AssistantThreadLogView.as_view()(
        request, thread_id=thread.thread_id, report_id=report_id
    )


def _open(thread: AIAssistantThread, ticket: str, report_id: str = "20261116_180000"):
    factory = APIRequestFactory()
    request = factory.get(
        f"/api/ai/assistants/threads/{thread.thread_id}/logs/{report_id}/", {"ticket": ticket}
    )
    return AssistantThreadLogView.as_view()(
        request, thread_id=thread.thread_id, report_id=report_id
    )


def test_open_without_ticket_is_401():
    thread = _thread()
    factory = APIRequestFactory()
    request = factory.get("/api/ai/assistants/threads/x/logs/20261116_180000/")
    response = AssistantThreadLogView.as_view()(
        request, thread_id=thread.thread_id, report_id="20261116_180000"
    )
    assert response.status_code == 401


def test_issue_without_login_is_401():
    thread = _thread()
    response = _issue(thread)
    assert response.status_code == 401
    assert "ticket" not in response.data


def test_issue_for_other_users_thread_is_404():
    owner = _user("owner-user")
    stranger = _user("stranger-user")
    thread = _thread(owner=owner.id)

    response = _issue(thread, user=stranger)

    assert response.status_code == 404
    assert "ticket" not in response.data


def test_owner_can_issue_ticket():
    owner = _user("owner-user")
    thread = _thread(owner=owner.id)

    response = _issue(thread, user=owner)

    assert response.status_code == 200
    assert response.data["ticket"]


def test_running_does_not_issue_ticket():
    owner = _user("owner-user")
    thread = _thread(owner=owner.id)
    thread.status = AIAssistantThread.STATUS_RUNNING
    thread.save(update_fields=["status"])

    response = _issue(thread, user=owner)

    assert response.status_code == 409
    assert "ticket" not in response.data


def test_expired_ticket_is_rejected(monkeypatch):
    thread = _thread()
    monkeypatch.setattr(log_ticket, "TICKET_TTL_S", -1)
    ticket = log_ticket.issue_log_ticket(thread.thread_id, "20261116_180000")

    response = _open(thread, ticket)

    assert response.status_code == 401


def test_per_user_ticket_limit_does_not_block_other_users(monkeypatch):
    monkeypatch.setattr(log_ticket, "MAX_TICKETS_PER_USER", 1)
    log_ticket._TICKETS.clear()

    assert log_ticket.issue_log_ticket("t1", "r1", user_id="u1")
    with pytest.raises(log_ticket.LogTicketError):
        log_ticket.issue_log_ticket("t1", "r2", user_id="u1")
    assert log_ticket.issue_log_ticket("t2", "r1", user_id="u2")


def test_issue_above_open_limit_is_rejected(monkeypatch):
    owner = _user("owner-user")
    thread = _thread(owner=owner.id)
    monkeypatch.setattr(log_ticket, "MAX_OPEN_TICKETS", 1)
    log_ticket._TICKETS.clear()

    first = _issue(thread, user=owner)
    second = _issue(thread, user=owner)

    assert first.status_code == 200
    assert second.status_code == 429
    assert "ticket" not in second.data
