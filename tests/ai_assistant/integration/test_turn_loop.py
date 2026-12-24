import threading

import pytest

from backend.apps.ai_assistant.models import AIAssistant, AIAssistantMessage, AIAssistantThread
from backend.apps.ai_assistant.services import assistant_threads
from backend.apps.model_config.models import AIModelConfig, AIModelSource

pytestmark = pytest.mark.integration


@pytest.fixture
def conversation(db):
    thread = AIAssistantThread.objects.create(
        thread_id="thread-loop-0001",
        assistant_id="A-LOOP",
        title="事件循环回归",
        snapshot={},
        status=AIAssistantThread.STATUS_RUNNING,
    )
    thread.messages.create(role=AIAssistantMessage.ROLE_USER, content="你好")
    return thread


def test_two_turns_reuse_one_event_loop(monkeypatch, conversation):
    worker_ids: list[int] = []

    async def fake_agent(thread_id, snapshot, **kwargs):
        worker_ids.append(threading.get_ident())
        return object()

    async def fake_reply(
        agent,
        content,
        *,
        assistant_id,
        thread_id,
        snapshot=None,
        observer=None,
        report_title=None,
        report_holder=None,
        history=None,
    ):
        worker_ids.append(threading.get_ident())
        return "好的", "report-loop", [], "fake-model"

    monkeypatch.setattr(
        "engines.backend_bridge.agents.thread_run.thread_agent",
        fake_agent,
    )
    monkeypatch.setattr(assistant_threads, "_reply", fake_reply)

    assistant_threads._run_turn(conversation.thread_id)
    assert AIAssistantThread.objects.get(pk=conversation.pk).status == (
        AIAssistantThread.STATUS_DONE
    )

    AIAssistantThread.objects.filter(pk=conversation.pk).update(
        status=AIAssistantThread.STATUS_RUNNING
    )
    assistant_threads._run_turn(conversation.thread_id)

    assert worker_ids, "回合没有在事件循环里执行"
    assert len(set(worker_ids)) == 1, f"两轮对话跑在不同线程/循环上：{worker_ids}"
    assert worker_ids[0] != threading.get_ident(), "回合不应留在调用线程里跑"
    assert AIAssistantThread.objects.get(pk=conversation.pk).status == (
        AIAssistantThread.STATUS_DONE
    )
    replies = conversation.messages.filter(role=AIAssistantMessage.ROLE_ASSISTANT).count()
    assert replies == 2


def _card() -> AIAssistant:
    source, _ = AIModelSource.objects.get_or_create(
        name="DEEPSEEK",
        defaults={
            "credential_type": "deepseek_credential",
            "api_key_env": "DEEPSEEK_API_KEY",
            "connection": {"base_url": "https://api.deepseek.com"},
            "kinds": ["chat"],
        },
    )
    config, _ = AIModelConfig.objects.get_or_create(
        source=source,
        model_name="deepseek-flash",
        defaults={"provider": "deepseek"},
    )
    return AIAssistant.objects.create(
        assistant_id="A-LOOP",
        display_name="循环助手",
        marker="teal",
        model_config=config,
        system_prompt="提示词",
        tools=[],
        release_state="published",
    )


def _idle_thread(thread_id: str) -> AIAssistantThread:
    _card()
    return AIAssistantThread.objects.create(
        thread_id=thread_id,
        assistant_id="A-LOOP",
        snapshot={"user_id": ""},
        status=AIAssistantThread.STATUS_IDLE,
    )


def test_send_clears_previous_cancel(db):
    from engines.backend_bridge.agents.thread_run import thread_cancel_token

    thread = _idle_thread("thread-cancel-reset")
    token = thread_cancel_token(thread.thread_id)
    token.cancel("用户取消")

    assistant_threads.send_message(thread, "再试一次", user_id="7")

    assert token.cancelled is False
    assert AIAssistantThread.objects.get(pk=thread.pk).status == AIAssistantThread.STATUS_RUNNING


def test_cancel_before_agent_blocks_turn(db):
    from engines.backend_bridge.agents.thread_run import thread_cancel_token

    thread = AIAssistantThread.objects.create(
        thread_id="thread-cancel-early",
        assistant_id="A-LOOP",
        snapshot={"user_id": ""},
        status=AIAssistantThread.STATUS_RUNNING,
    )
    assistant_threads.cancel_thread(thread)

    assert thread_cancel_token(thread.thread_id).cancelled
    assistant_threads._run_turn(thread.thread_id)
    assert not thread.messages.filter(role=AIAssistantMessage.ROLE_ASSISTANT).exists()
    assert AIAssistantThread.objects.get(pk=thread.pk).status == (
        AIAssistantThread.STATUS_CANCELLED
    )


def test_cancelled_turn_keeps_report_id(monkeypatch, conversation):
    from engines.ae_harness.middleware.control import RunCancelled

    async def fake_agent(thread_id, snapshot, **kwargs):
        return object()

    async def fake_reply(
        agent,
        content,
        *,
        assistant_id,
        thread_id,
        snapshot=None,
        observer=None,
        report_title=None,
        report_holder=None,
        history=None,
    ):
        report_holder["report_id"] = "report-cancelled"
        raise RunCancelled("用户取消")

    monkeypatch.setattr(
        "engines.backend_bridge.agents.thread_run.thread_agent",
        fake_agent,
    )
    monkeypatch.setattr(assistant_threads, "_reply", fake_reply)

    assistant_threads._run_turn(conversation.thread_id)

    reply = conversation.messages.filter(role=AIAssistantMessage.ROLE_ASSISTANT).last()
    assert reply is not None
    assert reply.report_id == "report-cancelled"
    assert AIAssistantThread.objects.get(pk=conversation.pk).status == (
        AIAssistantThread.STATUS_CANCELLED
    )


def test_second_send_is_busy(db):
    thread = _idle_thread("thread-double-send")
    assistant_threads.send_message(thread, "第一句", user_id="7")

    with pytest.raises(assistant_threads.ThreadBusyError):
        assistant_threads.send_message(thread, "第二句", user_id="7")

    assert thread.messages.filter(role=AIAssistantMessage.ROLE_USER).count() == 1


def test_failed_turn_keeps_report_id(monkeypatch, conversation):
    async def fake_agent(thread_id, snapshot, **kwargs):
        return object()

    async def fake_reply(
        agent,
        content,
        *,
        assistant_id,
        thread_id,
        snapshot=None,
        observer=None,
        report_title=None,
        report_holder=None,
        history=None,
    ):
        report_holder["report_id"] = "report-failed"
        raise RuntimeError("模型挂了")

    monkeypatch.setattr(
        "engines.backend_bridge.agents.thread_run.thread_agent",
        fake_agent,
    )
    monkeypatch.setattr(assistant_threads, "_reply", fake_reply)

    assistant_threads._run_turn(conversation.thread_id)

    reply = conversation.messages.filter(role=AIAssistantMessage.ROLE_ASSISTANT).last()
    assert reply is not None
    assert reply.report_id == "report-failed"
    assert AIAssistantThread.objects.get(pk=conversation.pk).status == (
        AIAssistantThread.STATUS_INTERRUPTED
    )


def test_delete_thread_drops_agent_cache(db):
    from engines.backend_bridge.agents import thread_run

    thread = _idle_thread("thread-drop-cache")
    thread_run._AGENTS[f"{thread.thread_id}|7"] = object()
    thread_run.thread_cancel_token(thread.thread_id)

    assistant_threads.delete_thread(thread)

    assert not any(key.startswith(f"{thread.thread_id}|") for key in thread_run._AGENTS)
    assert thread.thread_id not in thread_run._CANCELS


def test_run_turn_cleans_reports_when_thread_deleted(monkeypatch, tmp_path, db):
    import importlib

    from asgiref.sync import sync_to_async

    reports = importlib.import_module("engines.backend_bridge.reports")
    monkeypatch.setattr(reports, "ASSISTANT_LOG_ROOT", tmp_path)
    thread = AIAssistantThread.objects.create(
        thread_id="thread-delete-running",
        assistant_id="A-LOOP",
        snapshot={"user_id": ""},
        status=AIAssistantThread.STATUS_RUNNING,
    )

    async def fake_agent(thread_id, snapshot, **kwargs):
        return object()

    async def fake_reply(
        agent,
        content,
        *,
        assistant_id,
        thread_id,
        snapshot=None,
        observer=None,
        report_title=None,
        report_holder=None,
        history=None,
    ):
        await sync_to_async(AIAssistantThread.objects.filter(pk=thread.pk).delete)()
        folder = tmp_path / "A-LOOP" / thread.thread_id / "20261203_170000"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "report.html").write_text("<html></html>", encoding="utf-8")
        return "", "20261203_170000", [], "fake-model"

    monkeypatch.setattr(
        "engines.backend_bridge.agents.thread_run.thread_agent",
        fake_agent,
    )
    monkeypatch.setattr(assistant_threads, "_reply", fake_reply)

    assistant_threads._run_turn(thread.thread_id)

    assert not (tmp_path / "A-LOOP" / thread.thread_id).exists()


def test_turn_replays_previous_messages(monkeypatch, db):
    card = _card()
    thread = AIAssistantThread.objects.create(
        thread_id="thread-history",
        assistant_id=card.assistant_id,
        snapshot={"name": "循环助手"},
        status=AIAssistantThread.STATUS_RUNNING,
    )
    thread.messages.create(
        role=AIAssistantMessage.ROLE_USER,
        content="第一问",
        assistant_id=card.assistant_id,
        snapshot={"name": "循环助手"},
    )
    thread.messages.create(
        role=AIAssistantMessage.ROLE_ASSISTANT,
        content="第一答",
        assistant_id=card.assistant_id,
    )
    thread.messages.create(
        role=AIAssistantMessage.ROLE_USER,
        content="第二问",
        assistant_id=card.assistant_id,
        snapshot={"name": "循环助手"},
    )
    captured: dict = {}

    async def fake_agent(thread_id, snapshot, **kwargs):
        return object()

    async def fake_reply(
        agent,
        content,
        *,
        assistant_id,
        thread_id,
        snapshot=None,
        observer=None,
        report_title=None,
        report_holder=None,
        history=None,
    ):
        captured["history"] = history
        return "第二答", "report-history", [], "fake-model"

    monkeypatch.setattr(
        "engines.backend_bridge.agents.thread_run.thread_agent",
        fake_agent,
    )
    monkeypatch.setattr(assistant_threads, "_reply", fake_reply)

    assistant_threads._run_turn(thread.thread_id)

    history = captured["history"]
    assert [row["role"] for row in history] == ["user", "assistant"]
    assert [row["content"] for row in history] == ["第一问", "第一答"]
    assert history[1]["assistant_name"] == "循环助手"
