from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.api import grant_assistant_author
from backend.apps.ai_assistant.models import AIAssistant, AIAssistantMessage, AIAssistantThread
from backend.apps.ai_assistant.services import assistant_threads
from backend.apps.ai_assistant.views_drf import (
    AssistantSessionView,
    AssistantThreadDeleteView,
    AssistantThreadDetailView,
    AssistantThreadLogView,
    AssistantThreadStreamView,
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


def test_send_without_model_is_409():
    card = AIAssistant.objects.create(
        assistant_id="20261116_NOM",
        display_name="无模型",
        marker="teal",
        model_config=None,
        tools=[],
        release_state="published",
    )
    user = _user("thread-user-send")
    thread = AIAssistantThread.objects.create(
        thread_id="no-model-lane",
        assistant_id=card.assistant_id,
        user_id=str(user.id),
    )
    response = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "你好", "assistant_id": card.assistant_id},
        thread_id=thread.thread_id,
    )
    assert response.status_code == 409


def test_messages_are_paginated_from_the_latest_page():
    user = _user("paged-messages")
    thread = _thread("paged-lane", user=user)
    for index in range(1, 61):
        thread.messages.create(
            role=AIAssistantMessage.ROLE_USER,
            content=f"message {index}",
            assistant_id="20261116_K3M",
        )

    latest = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/?limit=20",
        thread_id=thread.thread_id,
    )
    assert latest.status_code == 200
    assert len(latest.data["messages"]) == 20
    assert latest.data["messages"][0]["content"] == "message 41"
    assert latest.data["has_more"] is True
    assert latest.data["next_before"] == latest.data["messages"][0]["id"]

    older = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        f"/api/ai/assistants/threads/x/?limit=20&before={latest.data['next_before']}",
        thread_id=thread.thread_id,
    )
    assert older.data["messages"][0]["content"] == "message 21"
    assert older.data["messages"][-1]["content"] == "message 40"
    assert older.data["has_more"] is True

    full = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert len(full.data["messages"]) == 60
    assert full.data["has_more"] is False


def test_stream_reads_turn_jsonl(tmp_path, monkeypatch):
    from engines.backend_bridge import reports

    monkeypatch.setattr(reports, "ASSISTANT_LOG_ROOT", tmp_path)
    card = _card()
    user = _user("stream-owner")
    thread = _thread("stream-lane", user=user)
    folder = tmp_path / card.assistant_id / thread.thread_id / "20261204_100000"
    folder.mkdir(parents=True)
    (folder / "stream.jsonl").write_text(
        "\n".join(
            [
                '{"seq":1,"t":"start","assistant_id":"20261116_K3M"}',
                '{"seq":2,"t":"delta","text":"第一段"}',
                '{"seq":3,"t":"done","status":"done"}',
                "",
            ]
        ),
        encoding="utf-8",
    )

    response = call(
        AssistantThreadStreamView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/stream/?after=1",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    assert [row["seq"] for row in response.data["rows"]] == [2, 3]
    assert response.data["seq"] == 3


def test_message_rows_include_turn_thinking(tmp_path, monkeypatch):
    from engines.backend_bridge import reports

    monkeypatch.setattr(reports, "ASSISTANT_LOG_ROOT", tmp_path)
    card = _card()
    user = _user("thinking-owner")
    thread = _thread("thinking-lane", user=user)
    folder = tmp_path / card.assistant_id / thread.thread_id / "20261204_110000"
    folder.mkdir(parents=True)
    (folder / "stream.jsonl").write_text(
        "\n".join(
            [
                '{"seq":1,"t":"thinking","text":"先确认设备"}',
                '{"seq":2,"t":"thinking","text":"，再回答"}',
                '{"seq":3,"t":"tool","name":"read_device","state":"start"}',
                '{"seq":4,"t":"tool","name":"read_device","state":"success"}',
                '{"seq":5,"t":"done","status":"done"}',
                "",
            ]
        ),
        encoding="utf-8",
    )
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="答案",
        report_id="20261204_110000",
        assistant_id=card.assistant_id,
    )

    response = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    assert response.data["messages"][0]["thinking"] == "先确认设备，再回答"
    assert response.data["messages"][0]["tools"] == [{"name": "read_device", "state": "success"}]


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
    user = _user("thread-user-time")
    thread = _thread(user=user)
    message = thread.messages.create(role=AIAssistantMessage.ROLE_USER, content="你好")
    response = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    row = response.data["messages"][0]
    assert row["content"] == "你好"
    assert row["created_at"].endswith("+08:00")
    assert row["created_at"].startswith(message.created_at.strftime("%Y-%m-%dT%H:%M"))


def _thread(title: str = "", user=None) -> AIAssistantThread:
    card = AIAssistant.objects.filter(assistant_id="20261116_K3M").first() or _card()
    owner = user or _user()
    return AIAssistantThread.objects.create(
        thread_id=f"t{card.assistant_id}",
        assistant_id=card.assistant_id,
        title=title,
        user_id=str(owner.id),
    )


def test_rename_thread_sets_title():
    user = _user()
    thread = _thread(user=user)
    response = call(
        AssistantThreadDetailView.as_view(),
        user,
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
    user = _user()
    thread = _thread(title="旧名字", user=user)
    response = call(
        AssistantThreadDetailView.as_view(),
        user,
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
    user = _user()
    thread = _thread(title="待删", user=user)
    thread.messages.create(role=AIAssistantMessage.ROLE_USER, content="你好")
    thread_pk = thread.pk
    response = call(
        AssistantThreadDeleteView.as_view(),
        user,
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

    read = call(
        AssistantThreadDetailView.as_view(),
        plain,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert read.status_code == 404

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


def test_threads_are_isolated_between_users():
    owner = _user("thread-owner-a")
    other = _user("thread-owner-b")
    thread = _thread(user=owner)
    thread_id = thread.thread_id

    listed_owner = call(
        AssistantSessionView.as_view(),
        owner,
        "get",
        "/api/ai/assistant/sessions/",
    )
    listed_other = call(
        AssistantSessionView.as_view(),
        other,
        "get",
        "/api/ai/assistant/sessions/",
    )
    assert [row["thread_id"] for row in listed_owner.data] == [thread_id]
    assert listed_other.data == []

    detail = call(
        AssistantThreadDetailView.as_view(),
        other,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread_id,
    )
    sent = call(
        AssistantThreadDetailView.as_view(),
        other,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "越权"},
        thread_id=thread_id,
    )
    renamed = call(
        AssistantThreadDetailView.as_view(),
        other,
        "patch",
        "/api/ai/assistants/threads/x/",
        {"title": "越权"},
        thread_id=thread_id,
    )
    cancelled = call(
        AssistantThreadDetailView.as_view(),
        other,
        "delete",
        "/api/ai/assistants/threads/x/",
        thread_id=thread_id,
    )
    deleted = call(
        AssistantThreadDeleteView.as_view(),
        other,
        "post",
        f"/api/ai/assistants/threads/{thread_id}/delete/",
        thread_id=thread_id,
    )
    assert [detail.status_code, sent.status_code, renamed.status_code] == [404, 404, 404]
    assert [cancelled.status_code, deleted.status_code] == [404, 404]

    thread.refresh_from_db()
    assert thread.user_id == str(owner.id)
    assert thread.status == AIAssistantThread.STATUS_IDLE
    assert thread.title == ""
    assert not thread.messages.exists()

    still_mine = call(
        AssistantThreadDetailView.as_view(),
        owner,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread_id,
    )
    assert still_mine.status_code == 200


def test_cancel_then_send_again():
    user = _user("thread-cancel-resend")
    thread = _thread(user=user)
    thread_id = thread.thread_id
    first = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "第一句"},
        thread_id=thread_id,
    )
    cancelled = call(
        AssistantThreadDetailView.as_view(),
        user,
        "delete",
        "/api/ai/assistants/threads/x/",
        thread_id=thread_id,
    )
    second = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "第二句"},
        thread_id=thread_id,
    )
    assert first.status_code == 202
    assert cancelled.status_code == 200
    assert second.status_code == 202
    assert AIAssistantThread.objects.get(thread_id=thread_id).status == (
        AIAssistantThread.STATUS_RUNNING
    )


def test_cancel_finished_thread_does_not_block_resend():
    user = _user("thread-cancel-done")
    thread = _thread(user=user)
    thread_id = thread.thread_id
    first = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "第一句"},
        thread_id=thread_id,
    )
    AIAssistantThread.objects.filter(thread_id=thread_id).update(
        status=AIAssistantThread.STATUS_DONE
    )
    cancelled = call(
        AssistantThreadDetailView.as_view(),
        user,
        "delete",
        "/api/ai/assistants/threads/x/",
        thread_id=thread_id,
    )
    second = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "第二句"},
        thread_id=thread_id,
    )
    assert first.status_code == 202
    assert cancelled.status_code == 200
    assert second.status_code == 202


def test_delete_thread_removes_report_directory(tmp_path, monkeypatch):
    from backend.apps.ai_assistant.views_drf import AssistantThreadDeleteView
    from engines.backend_bridge import reports

    monkeypatch.setattr(reports, "ASSISTANT_LOG_ROOT", tmp_path)
    card = _card()
    user = _user("thread-delete-logs")
    thread = _thread("delete-logs", user=user)
    folder = tmp_path / card.assistant_id / thread.thread_id / "20261203_170000"
    folder.mkdir(parents=True)
    (folder / "report.html").write_text("<html></html>", encoding="utf-8")

    response = call(
        AssistantThreadDeleteView.as_view(),
        user,
        "post",
        f"/api/ai/assistants/threads/{thread.thread_id}/delete/",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    assert not (tmp_path / card.assistant_id / thread.thread_id).exists()


def test_stale_running_thread_is_marked_interrupted_on_read():
    from datetime import timedelta

    from django.utils import timezone

    card = _card()
    user = _user("thread-stale")
    thread = AIAssistantThread.objects.create(
        thread_id="stale-thread",
        assistant_id=card.assistant_id,
        user_id=str(user.id),
        status=AIAssistantThread.STATUS_RUNNING,
        heartbeat_at=timezone.now() - timedelta(seconds=120),
    )
    response = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert response.status_code == 200
    assert response.data["status"] == AIAssistantThread.STATUS_INTERRUPTED
    assert AIAssistantThread.objects.get(pk=thread.pk).status == (
        AIAssistantThread.STATUS_INTERRUPTED
    )
    again = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=thread.thread_id,
    )
    assert again.data["status"] == AIAssistantThread.STATUS_INTERRUPTED

    fresh = AIAssistantThread.objects.create(
        thread_id="fresh-thread",
        assistant_id=card.assistant_id,
        user_id=str(user.id),
        status=AIAssistantThread.STATUS_RUNNING,
        heartbeat_at=timezone.now(),
    )
    fresh_response = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=fresh.thread_id,
    )
    assert fresh_response.data["status"] == AIAssistantThread.STATUS_RUNNING
    assert AIAssistantThread.objects.get(pk=fresh.pk).status == (AIAssistantThread.STATUS_RUNNING)


def _other_card() -> AIAssistant:
    return AIAssistant.objects.create(
        assistant_id="20261116_K3N",
        display_name="小助手B",
        marker="moss",
        model_config=_config(),
        system_prompt="B 提示词",
        agent_kind="verifier",
        tools=[],
        release_state="published",
    )


def test_session_list_can_start_without_assistant():
    user = _user("session-owner")
    created = call(
        AssistantSessionView.as_view(),
        user,
        "post",
        "/api/ai/assistant/sessions/",
    )
    assert created.status_code == 201
    thread = AIAssistantThread.objects.get(thread_id=created.data["thread_id"])
    assert thread.user_id == str(user.id)
    assert thread.assistant_id == ""

    listed = call(
        AssistantSessionView.as_view(),
        user,
        "get",
        "/api/ai/assistant/sessions/",
    )
    assert [row["thread_id"] for row in listed.data] == [thread.thread_id]


def test_session_list_searches_title_and_assistant():
    user = _user("session-search")
    card = _card()
    first = _thread("登录回归", user=user)
    second = AIAssistantThread.objects.create(
        thread_id="search-second",
        assistant_id=card.assistant_id,
        title="设备管理",
        user_id=str(user.id),
    )

    by_title = call(
        AssistantSessionView.as_view(),
        user,
        "get",
        "/api/ai/assistant/sessions/?q=%E7%99%BB%E5%BD%95",
    )
    assert [row["thread_id"] for row in by_title.data] == [first.thread_id]

    by_assistant = call(
        AssistantSessionView.as_view(),
        user,
        "get",
        "/api/ai/assistant/sessions/?q=%E5%B0%8F%E5%8A%A9",
    )
    assert {row["thread_id"] for row in by_assistant.data} == {
        first.thread_id,
        second.thread_id,
    }
    assert card.assistant_id


def test_session_list_is_paginated():
    user = _user("session-page")
    card = _card()
    for index in range(60):
        AIAssistantThread.objects.create(
            thread_id=f"page-lane-{index}",
            assistant_id=card.assistant_id,
            title=f"会话 {index}",
            user_id=str(user.id),
        )

    first = call(
        AssistantSessionView.as_view(),
        user,
        "get",
        "/api/ai/assistant/sessions/?limit=20&offset=0",
    )
    assert len(first.data["sessions"]) == 20
    assert first.data["has_more"] is True

    second = call(
        AssistantSessionView.as_view(),
        user,
        "get",
        "/api/ai/assistant/sessions/?limit=20&offset=20",
    )
    assert len(second.data["sessions"]) == 20
    assert second.data["has_more"] is True
    ids = {row["thread_id"] for row in first.data["sessions"]}
    assert ids.isdisjoint({row["thread_id"] for row in second.data["sessions"]})


def test_send_can_switch_assistant_in_same_thread():
    card_a = _card()
    card_b = _other_card()
    user = _user("session-switch")
    thread = _thread("switch-lane", user=user)

    first = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "先问 A"},
        thread_id=thread.thread_id,
    )
    AIAssistantThread.objects.filter(pk=thread.pk).update(status=AIAssistantThread.STATUS_IDLE)
    second = call(
        AssistantThreadDetailView.as_view(),
        user,
        "post",
        "/api/ai/assistants/threads/x/",
        {"content": "再问 B", "assistant_id": card_b.assistant_id},
        thread_id=thread.thread_id,
    )
    assert [first.status_code, second.status_code] == [202, 202]

    thread.refresh_from_db()
    assert thread.assistant_id == card_b.assistant_id
    users = list(thread.messages.filter(role=AIAssistantMessage.ROLE_USER).order_by("id"))
    assert [row.assistant_id for row in users] == [card_a.assistant_id, card_b.assistant_id]
    assert users[0].snapshot["name"] == "小助"
    assert users[1].snapshot["name"] == "小助手B"


def test_logs_carry_turn_assistant_id():
    card_a = _card()
    card_b = _other_card()
    user = _user("session-logs")
    thread = _thread("logs-assistant", user=user)
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="A 的回复",
        report_id="r-a",
        assistant_id=card_a.assistant_id,
    )
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="B 的回复",
        report_id="r-b",
        assistant_id=card_b.assistant_id,
    )

    response = call(
        AssistantThreadLogView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/logs/",
        thread_id=thread.thread_id,
    )
    assert [row["assistant_id"] for row in response.data] == [
        card_a.assistant_id,
        card_b.assistant_id,
    ]


def test_empty_session_can_be_opened_before_choosing_assistant():
    user = _user("empty-session")
    created = call(
        AssistantSessionView.as_view(),
        user,
        "post",
        "/api/ai/assistant/sessions/",
    )
    response = call(
        AssistantThreadDetailView.as_view(),
        user,
        "get",
        "/api/ai/assistants/threads/x/",
        thread_id=created.data["thread_id"],
    )
    assert response.status_code == 200
    assert response.data["messages"] == []
    assert response.data["status"] == AIAssistantThread.STATUS_IDLE


def test_session_records_initiator():
    user = _user("thread-initiator")
    created = call(
        AssistantSessionView.as_view(),
        user,
        "post",
        "/api/ai/assistant/sessions/",
    )
    thread = AIAssistantThread.objects.get(thread_id=created.data["thread_id"])
    assert thread.user_id == str(user.id)
    assert thread.status == AIAssistantThread.STATUS_IDLE


def test_cancel_flag_wakes_local_turn():
    from django.utils import timezone

    from engines.backend_bridge.agents.thread_run import thread_cancel_token

    user = _user("cancel-flag")
    thread = _thread("cancel-flag-lane", user=user)
    thread.status = AIAssistantThread.STATUS_RUNNING
    thread.heartbeat_at = timezone.now()
    thread.cancel_requested_at = timezone.now()
    thread.save(update_fields=["status", "heartbeat_at", "cancel_requested_at"])

    token = thread_cancel_token(thread.thread_id)
    token.clear()
    assistant_threads._beat(thread.thread_id)

    assert token.cancelled
    token.clear()


def test_cancelled_turn_does_not_finish_as_done():
    from django.utils import timezone

    user = _user("cancel-finish")
    thread = _thread("cancel-finish-lane", user=user)
    thread.status = AIAssistantThread.STATUS_RUNNING
    thread.cancel_requested_at = timezone.now()
    thread.save(update_fields=["status", "cancel_requested_at"])

    assistant_threads.finish_message(
        thread,
        "完成",
        status=AIAssistantThread.STATUS_DONE,
    )

    thread.refresh_from_db()
    assert thread.status == AIAssistantThread.STATUS_CANCELLED
