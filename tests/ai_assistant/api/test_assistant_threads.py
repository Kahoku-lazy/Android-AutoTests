from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AIAssistant, AIAssistantMessage, AIAssistantThread
from backend.apps.ai_assistant.views_drf import (
    AssistantThreadDeleteView,
    AssistantThreadDetailView,
    AssistantThreadView,
)
from backend.apps.model_config.models import AIModelConfig

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _user(name: str = "thread-user"):
    return get_user_model().objects.create_user(username=name, password="pass")


def _config() -> AIModelConfig:
    config, _ = AIModelConfig.objects.get_or_create(
        api_key_env="DEEPSEEK_API_KEY",
        model_name="deepseek-flash",
        defaults={"provider": "deepseek", "base_url": "https://api.deepseek.com"},
    )
    return config


def _card() -> AIAssistant:
    return AIAssistant.objects.create(
        assistant_id="20261116_K3M",
        display_name="小助",
        marker="teal",
        model_config=_config(),
        system_prompt="提示词",
        agent_kind="executor",
        tools=[],
        release_state="published",
    )


def call(view, user, method, path, data=None, **kwargs):
    factory = APIRequestFactory()
    request = getattr(factory, method)(path, data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return view(request, **kwargs)


def test_create_thread_does_not_run_model():
    card = _card()
    response = call(
        AssistantThreadView.as_view(),
        _user(),
        "post",
        "/api/ai/assistants/x/threads/",
        assistant_id=card.assistant_id,
    )
    assert response.status_code == 201
    thread = AIAssistantThread.objects.get(thread_id=response.data["thread_id"])
    assert thread.status == "idle"
    assert thread.snapshot == {}


def test_send_without_model_is_409():
    card = AIAssistant.objects.create(
        assistant_id="20261116_NOM",
        display_name="无模型",
        marker="teal",
        model_config=None,
        tools=[],
        release_state="published",
    )
    created = call(
        AssistantThreadView.as_view(),
        _user(),
        "post",
        "/api/ai/assistants/x/threads/",
        assistant_id=card.assistant_id,
    )
    response = call(
        AssistantThreadDetailView.as_view(),
        _user("thread-user-send"),
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "你好"},
        thread_id=created.data["thread_id"],
    )
    assert response.status_code == 409


def test_poll_unknown_thread_is_404():
    response = call(
        AssistantThreadDetailView.as_view(),
        _user(),
        "get",
        "/api/ai/assistants/threads/missing/",
        thread_id="missing",
    )
    assert response.status_code == 404


def test_poll_messages_carry_local_time():
    thread = _thread()
    message = thread.messages.create(role=AIAssistantMessage.ROLE_USER, content="你好")
    response = call(
        AssistantThreadDetailView.as_view(),
        _user("thread-user-time"),
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    row = response.data["messages"][0]
    assert row["content"] == "你好"
    assert row["created_at"].endswith("+08:00")
    assert row["created_at"].startswith(message.created_at.strftime("%Y-%m-%dT%H:%M"))


def _thread(title: str = "") -> AIAssistantThread:
    card = AIAssistant.objects.filter(assistant_id="20261116_K3M").first() or _card()
    return AIAssistantThread.objects.create(
        thread_id=f"t{card.assistant_id}",
        assistant_id=card.assistant_id,
        title=title,
    )


def test_rename_thread_sets_title():
    thread = _thread()
    response = call(
        AssistantThreadDetailView.as_view(),
        _user(),
        "patch",
        "/api/ai/assistants/threads/x/",
        {"title": "  第一轮排查  "},
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    thread.refresh_from_db()
    assert thread.title == "第一轮排查"
    assert response.data["title"] == "第一轮排查"


def test_rename_thread_with_blank_title_resets_to_default():
    thread = _thread(title="旧名字")
    response = call(
        AssistantThreadDetailView.as_view(),
        _user(),
        "patch",
        "/api/ai/assistants/threads/x/",
        {"title": "   "},
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    thread.refresh_from_db()
    assert thread.title == ""


def test_rename_unknown_thread_is_404():
    response = call(
        AssistantThreadDetailView.as_view(),
        _user(),
        "patch",
        "/api/ai/assistants/threads/missing/",
        {"title": "x"},
        thread_id="missing",
    )
    assert response.status_code == 404


def test_delete_thread_removes_messages():
    thread = _thread(title="待删")
    thread.messages.create(role=AIAssistantMessage.ROLE_USER, content="你好")
    thread_pk = thread.pk
    response = call(
        AssistantThreadDeleteView.as_view(),
        _user(),
        "post",
        f"/api/ai/assistants/threads/{thread.thread_id}/delete/",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    assert response.data["deleted"] is True
    assert not AIAssistantThread.objects.filter(thread_id=thread.thread_id).exists()
    assert not AIAssistantMessage.objects.filter(thread_id=thread_pk).exists()


def test_delete_unknown_thread_is_404():
    response = call(
        AssistantThreadDeleteView.as_view(),
        _user(),
        "post",
        "/api/ai/assistants/threads/missing/delete/",
        thread_id="missing",
    )
    assert response.status_code == 404


def test_draft_thread_surfaces_are_hidden_from_plain_user():
    from backend.apps.ai_assistant.api import grant_assistant_author

    card = _card()
    card.release_state = "draft"
    card.save(update_fields=["release_state"])
    thread = AIAssistantThread.objects.create(
        thread_id="draft-thread-1",
        assistant_id=card.assistant_id,
        title="草稿栏",
    )
    thread.messages.create(role=AIAssistantMessage.ROLE_USER, content="私密")
    plain = _user("draft-plain")

    created = call(
        AssistantThreadView.as_view(),
        plain,
        "post",
        "/api/ai/assistants/x/threads/",
        assistant_id=card.assistant_id,
    )
    listed = call(
        AssistantThreadView.as_view(),
        plain,
        "get",
        "/api/ai/assistants/x/threads/",
        assistant_id=card.assistant_id,
    )
    read = call(
        AssistantThreadDetailView.as_view(),
        plain,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert created.status_code == 404
    assert listed.status_code == 404
    assert read.status_code == 404
    assert not AIAssistantThread.objects.exclude(pk=thread.pk).exists()

    author = _user("draft-author")
    grant_assistant_author(author.id)
    allowed = call(
        AssistantThreadDetailView.as_view(),
        author,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert allowed.status_code == 200
    assert allowed.data["messages"][0]["content"] == "私密"


def test_send_freezes_display_name_and_agent_kind():
    from backend.apps.ai_assistant.services import assistant_threads

    card = AIAssistant.objects.create(
        assistant_id="20261116_NAM",
        display_name="小助",
        marker="teal",
        model_config=_config(),
        system_prompt="提示词",
        agent_kind="executor",
        tools=[],
        release_state="published",
    )
    thread = AIAssistantThread.objects.create(
        thread_id="name-thread", assistant_id=card.assistant_id
    )

    assistant_threads.send_message(thread, "你好")
    thread.refresh_from_db()

    assert thread.snapshot["name"] == "小助"
    assert thread.snapshot["role_name"] == "executor"
    assert thread.snapshot["agent_kind"] == "executor"
    assert thread.owner_instance
    assert thread.heartbeat_at is not None


def test_sweep_marks_only_stale_running():
    from datetime import timedelta

    from django.utils import timezone

    from backend.apps.ai_assistant.services import assistant_threads

    card = _card()
    now = timezone.now()
    fresh = AIAssistantThread.objects.create(
        thread_id="sweep-fresh",
        assistant_id=card.assistant_id,
        status=AIAssistantThread.STATUS_RUNNING,
        heartbeat_at=now,
    )
    stale = AIAssistantThread.objects.create(
        thread_id="sweep-stale",
        assistant_id=card.assistant_id,
        status=AIAssistantThread.STATUS_RUNNING,
        heartbeat_at=now - timedelta(seconds=120),
    )
    legacy = AIAssistantThread.objects.create(
        thread_id="sweep-legacy",
        assistant_id=card.assistant_id,
        status=AIAssistantThread.STATUS_RUNNING,
    )
    AIAssistantThread.objects.filter(pk=legacy.pk).update(updated_at=now - timedelta(seconds=120))
    done = AIAssistantThread.objects.create(
        thread_id="sweep-done",
        assistant_id=card.assistant_id,
        status=AIAssistantThread.STATUS_DONE,
        heartbeat_at=now - timedelta(seconds=120),
    )

    first = assistant_threads.sweep_stale_running(now)
    second = assistant_threads.sweep_stale_running(now)

    assert (first, second) == (2, 0)
    fresh.refresh_from_db()
    stale.refresh_from_db()
    legacy.refresh_from_db()
    done.refresh_from_db()
    assert fresh.status == AIAssistantThread.STATUS_RUNNING
    assert stale.status == AIAssistantThread.STATUS_INTERRUPTED
    assert legacy.status == AIAssistantThread.STATUS_INTERRUPTED
    assert done.status == AIAssistantThread.STATUS_DONE


def test_create_thread_records_initiator():
    card = _card()
    user = _user("thread-owner")
    response = call(
        AssistantThreadView.as_view(),
        user,
        "post",
        "/api/ai/assistants/x/threads/",
        assistant_id=card.assistant_id,
    )

    thread = AIAssistantThread.objects.get(thread_id=response.data["thread_id"])
    assert thread.user_id == str(user.id)
