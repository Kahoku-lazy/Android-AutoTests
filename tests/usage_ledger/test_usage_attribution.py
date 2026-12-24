from __future__ import annotations

import asyncio

from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from django.db import OperationalError

from backend.apps.ai_assistant.services import assistant_threads
from backend.apps.knowledge_search import retrieval
from backend.apps.knowledge_search.models import RetrievalSettings
from backend.apps.model_config.models import AIModelConfig, AIModelSource
from backend.apps.task_list import task_runner
from backend.apps.usage_ledger import api as usage_ledger_api
from backend.apps.usage_ledger.api import (
    record_embedding_usages,
    record_run_usages,
)
from backend.apps.usage_ledger.models import ModelUsage
from engines.ae_harness.event.record import AgentEventRecorder
from engines.ae_harness.event.usage import TokenUsage
from engines.ae_harness.knowledge.usage import UsageEvent, UsageRecordingEmbedding

pytestmark = [pytest.mark.django_db, pytest.mark.integration]


def _config(kind: str = "chat", model_name: str = "deepseek-flash", suffix: str = "a"):
    if kind == "embedding":
        credential_type = "dashscope_credential"
        api_key_env = "DASHSCOPE_API_KEY"
        connection = {"base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1"}
    else:
        credential_type = "deepseek_credential"
        api_key_env = "DEEPSEEK_API_KEY"
        connection = {"base_url": "https://api.deepseek.com"}
    source = AIModelSource.objects.create(
        name=f"USAGE-{suffix}",
        credential_type=credential_type,
        api_key_env=api_key_env,
        connection=connection,
        kinds=[kind],
    )
    return AIModelConfig.objects.create(
        provider="公司网关",
        source=source,
        model_kind=kind,
        model_name=model_name,
        model_class="deepseek_chat" if kind == "chat" else "",
        dimensions=1024 if kind == "embedding" else None,
    )


def _usage(**overrides):
    row = {
        "round": 1,
        "model": "deepseek-chat",
        "api_key_env": "OPENAI_API_KEY",
        "billing_provider": "deepseek",
        "model_config_id": None,
        "started_at": "2026-12-22_10-00-00.000",
        "input_tokens": 10,
        "output_tokens": 2,
        "cache_input_tokens": 0,
        "cache_creation_input_tokens": 0,
    }
    row.update(overrides)
    return row


def test_record_run_usages_uses_explicit_attribution_and_row_model_priority():
    config = _config()
    items = [
        _usage(
            round=1,
            model="item-visible-model",
            model_name="ignored-name",
            billing_provider="deepseek",
            model_config_id=config.id,
        ),
        _usage(round=2, model="", model_name="name-fallback", billing_provider="openai"),
        _usage(round=3, model="", model_name="", billing_provider="dashscope"),
    ]

    record_run_usages(items, execution_id="exec-1", model="outcome-model", source="task")

    by_model = {row.model: row for row in ModelUsage.objects.all()}
    first = by_model["item-visible-model"]
    assert first.provider == "deepseek"
    assert first.model_config_id == config.id
    assert first.metadata["api_key_env"] == "OPENAI_API_KEY"
    assert by_model["name-fallback"].model_config_id is None
    assert by_model["outcome-model"].provider == "dashscope"


def test_missing_attribution_only_falls_back_by_model_name_not_api_key_env():
    config = _config()
    record_run_usages(
        [
            _usage(
                round=1,
                model="grok-4.7",
                api_key_env="DEEPSEEK_API_KEY",
                billing_provider="",
                model_config_id=config.id,
            )
        ],
        execution_id="exec-fallback",
        source="task",
    )
    row = ModelUsage.objects.get()
    assert row.provider == "openai"
    assert row.model_config_id is None
    assert row.metadata["attribution_source"] == "model_name_fallback"

    record_run_usages(
        [
            _usage(
                round=2,
                model="grok-4.7",
                api_key_env="DEEPSEEK_API_KEY",
                billing_provider="deepseek",
                model_config_id=config.id,
            )
        ],
        execution_id="exec-fallback",
        source="task",
    )
    explicit = ModelUsage.objects.get(event_id="task:exec-fallback:2")
    assert explicit.provider == "deepseek"
    assert explicit.model_config_id == config.id
    assert "attribution_source" not in explicit.metadata


def test_deleting_model_config_preserves_ledger_rows_and_nulls_fk():
    config = _config()
    record_run_usages(
        [_usage(model_config_id=config.id, billing_provider="openai")],
        execution_id="exec-delete",
        source="chat",
    )
    config.delete()
    row = ModelUsage.objects.get(event_id="chat:exec-delete:1")
    assert row.model_config_id is None
    assert row.provider == "openai"
    assert row.model == "deepseek-chat"
    assert row.input_tokens == 10


def test_record_embedding_usages_uses_event_attribution_and_keeps_metadata():
    config = _config(kind="embedding", model_name="text-embedding-v4")
    record_embedding_usages(
        [
            {
                "model": "text-embedding-v4",
                "api_key_env": "OPENAI_API_KEY#misleading",
                "billing_provider": "dashscope",
                "model_config_id": config.id,
                "tokens": 7,
                "time": 0.2,
                "phase": "retrieve",
                "base": "kb_a",
                "occurred_at": "2026-12-22T10:00:00",
                "usage_id": "u-1",
            }
        ],
        execution_id="exec-embed",
    )
    row = ModelUsage.objects.get(event_id="knowledge:exec-embed:u-1")
    assert row.provider == "dashscope"
    assert row.model_config_id == config.id
    assert row.metadata["phase"] == "retrieve"
    assert row.metadata["base"] == "kb_a"
    assert row.metadata["api_key_env"] == "OPENAI_API_KEY#misleading"
    assert "attribution_source" not in row.metadata


def test_explicit_other_provider_is_not_overwritten_by_model_name():
    chat_config = _config(model_name="qwen-max", suffix="other-chat")
    embedding_config = _config(
        kind="embedding",
        model_name="qwen-embedding",
        suffix="other-embed",
    )
    record_run_usages(
        [
            _usage(
                round=1,
                model="qwen-max",
                billing_provider="other",
                model_config_id=chat_config.id,
            )
        ],
        execution_id="exec-other-chat",
        source="task",
    )
    chat_row = ModelUsage.objects.get(event_id="task:exec-other-chat:1")
    assert chat_row.provider == "other"

    record_embedding_usages(
        [
            {
                "model": "qwen-embedding",
                "billing_provider": "other",
                "model_config_id": embedding_config.id,
                "tokens": 5,
                "occurred_at": "2026-12-22T10:00:00",
                "usage_id": "u-other",
            }
        ],
        execution_id="exec-other-embed",
    )
    embedding_row = ModelUsage.objects.get(event_id="knowledge:exec-other-embed:u-other")
    assert embedding_row.provider == "other"


def test_record_run_usages_isolates_failing_rows_and_writes_later_rows():
    config = _config(suffix="isolate-good")
    written = record_run_usages(
        [
            _usage(
                round=1,
                model="bad-row-model",
                billing_provider="deepseek",
                model_config_id="not-an-int",
            ),
            _usage(
                round=2,
                model="qwen-good",
                billing_provider="other",
                model_config_id=config.id,
            ),
        ],
        execution_id="exec-isolate",
        source="task",
    )
    assert written == 1
    assert not ModelUsage.objects.filter(event_id="task:exec-isolate:1").exists()
    row = ModelUsage.objects.get(event_id="task:exec-isolate:2")
    assert row.provider == "other"
    assert row.model_config_id == config.id


def test_record_usage_retries_without_stale_model_config_reference():
    config = _config(suffix="stale-fk")
    config_id = config.id
    config.delete()

    written = record_run_usages(
        [
            _usage(
                round=1,
                model="deepseek-chat",
                billing_provider="other",
                model_config_id=config_id,
            )
        ],
        execution_id="exec-stale",
        source="task",
    )

    assert written == 1
    row = ModelUsage.objects.get(event_id="task:exec-stale:1")
    assert row.model_config_id is None
    assert row.provider == "other"
    assert row.metadata["stale_model_config_id"] == config_id
    assert row.input_tokens == 10
    assert row.output_tokens == 2


def test_record_usage_does_not_degrade_valid_row_on_event_id_race(monkeypatch):
    config = _config(suffix="race")
    record_run_usages(
        [
            _usage(
                round=1,
                model="deepseek-chat",
                billing_provider="deepseek",
                model_config_id=config.id,
            )
        ],
        execution_id="exec-race",
        source="task",
    )
    winner = ModelUsage.objects.get(event_id="task:exec-race:1")
    original_provider = winner.provider
    original_config_id = winner.model_config_id

    real_filter = ModelUsage.objects.filter
    calls = []

    def fake_filter(*args, **kwargs):
        if not calls:
            calls.append(1)

            class _Empty:
                def first(self):
                    return None

            return _Empty()
        return real_filter(*args, **kwargs)

    monkeypatch.setattr(ModelUsage.objects, "filter", fake_filter)
    written = record_run_usages(
        [
            _usage(
                round=1,
                model="other-model",
                billing_provider="other",
                model_config_id=config.id,
            )
        ],
        execution_id="exec-race",
        source="task",
    )

    assert written == 0
    winner.refresh_from_db()
    assert winner.provider == original_provider
    assert winner.model_config_id == original_config_id
    assert "stale_model_config_id" not in winner.metadata


def test_record_usage_degrades_when_config_existence_check_db_fails(monkeypatch):
    def broken_get_model(*args, **kwargs):
        raise OperationalError("db unavailable")

    monkeypatch.setattr(usage_ledger_api.apps, "get_model", broken_get_model)
    written = record_run_usages(
        [
            _usage(
                round=1,
                model="deepseek-chat",
                billing_provider="deepseek",
                model_config_id=123,
            )
        ],
        execution_id="exec-db-down",
        source="task",
    )

    assert written == 0
    assert not ModelUsage.objects.filter(execution_id="exec-db-down").exists()


def test_embedding_config_and_wrapper_pass_attribution_into_drained_events():
    config = _config(kind="embedding", model_name="text-embedding-v4")
    RetrievalSettings.objects.create(
        embedding_model_id=config.id,
        top_k=4,
        score_threshold=0.45,
        chunk_size=400,
        chunk_overlap=60,
    )
    built = retrieval._platform_config()
    assert built.embedding.model_config_id == config.id
    assert built.embedding.billing_provider == "dashscope"

    class FakeEmbeddingModel:
        model = "text-embedding-v4"
        dimensions = 1024
        supports_multimodal = False

        async def __call__(self, inputs, **kwargs):
            return SimpleNamespace(usage=SimpleNamespace(tokens=5, time=0.2))

    wrapper = UsageRecordingEmbedding(
        FakeEmbeddingModel(),
        "DASHSCOPE_API_KEY#misleading",
        model_config_id=config.id,
        billing_provider="dashscope",
    )
    asyncio.run(wrapper(["hello"]))
    events = wrapper.drain_events()
    assert len(events) == 1
    payload = events[0].as_dict()
    assert payload["model_config_id"] == config.id
    assert payload["billing_provider"] == "dashscope"
    assert payload["api_key_env"] == "DASHSCOPE_API_KEY#misleading"


def test_task_record_runner_keeps_each_task_rows_explicit_attribution():
    first = _config(suffix="task-a")
    second = _config(suffix="task-b")
    task_runner._record_task_usages(
        [
            _usage(round=1, model="model-a", billing_provider="deepseek", model_config_id=first.id),
            _usage(round=2, model="model-b", billing_provider="openai", model_config_id=second.id),
        ],
        task_id=77,
        model="outcome-model",
    )
    rows = {row.event_id: row for row in ModelUsage.objects.filter(execution_id="77")}
    assert rows["task:77:1"].model == "model-a"
    assert rows["task:77:1"].provider == "deepseek"
    assert rows["task:77:1"].model_config_id == first.id
    assert rows["task:77:2"].model == "model-b"
    assert rows["task:77:2"].provider == "openai"
    assert rows["task:77:2"].model_config_id == second.id


def test_chat_record_usage_uses_snapshot_attribution_and_derives_legacy_billing():
    config = _config()
    snapshot = {
        "model_config_id": config.id,
        "credential_type": "deepseek_credential",
        "provider": "展示名称",
        "api_key_env": "OPENAI_API_KEY#wrong-label",
    }
    attribution = assistant_threads._snapshot_attribution(snapshot)
    assert attribution == {"model_config_id": config.id, "billing_provider": "deepseek"}
    assistant_threads._record_chat_usages(
        "thread-attrib",
        [
            _usage(
                round=1,
                model="deepseek-chat",
                api_key_env="OPENAI_API_KEY#wrong-label",
                billing_provider="",
                model_config_id=None,
            )
        ],
        "outcome-model",
        attribution=attribution,
    )
    row = ModelUsage.objects.get(event_id="chat:thread-attrib:1")
    assert row.provider == "deepseek"
    assert row.model_config_id == config.id
    assert row.model == "deepseek-chat"

    binding = task_runner._binding(
        {
            "run_name": "执行者",
            "system_prompt": "提示词",
            "provider": "展示名称",
            "credential_type": "deepseek_credential",
            "api_key_env": "OPENAI_API_KEY#wrong-label",
            "model_name": "deepseek-chat",
            "model_config_id": config.id,
        }
    )
    assert binding.model_config_id == config.id
    assert binding.billing_provider == "deepseek"


def test_task_binding_uses_canonical_billing_provider_helper():
    binding = task_runner._binding(
        {
            "run_name": "执行者",
            "system_prompt": "提示词",
            "provider": "展示名称",
            "credential_type": " deepseek_credential ",
            "api_key_env": "DEEPSEEK_API_KEY",
            "model_name": "deepseek-chat",
        }
    )
    assert binding.billing_provider == "deepseek"

    empty = task_runner._binding(
        {
            "run_name": "执行者",
            "system_prompt": "提示词",
            "provider": "展示名称",
            "credential_type": "",
            "api_key_env": "DEEPSEEK_API_KEY",
            "model_name": "deepseek-chat",
        }
    )
    assert empty.billing_provider == ""


@dataclass
class _ReplyStart:
    reply_id: str
    name: str


@dataclass
class _ModelStart:
    model_name: str


@dataclass
class _ModelEnd:
    reply_id: str
    input_tokens: int
    output_tokens: int
    cache_input_tokens: int = 0
    cache_creation_input_tokens: int = 0
    finished_reason: str = "stop"


_ReplyStart.__name__ = "ReplyStartEvent"
_ModelStart.__name__ = "ModelCallStartEvent"
_ModelEnd.__name__ = "ModelCallEndEvent"


def test_event_recorder_binds_reply_attribution_for_chat_and_sop_roles(tmp_path):
    recorder = AgentEventRecorder(
        tmp_path,
        "assistant",
        api_key_env="DEEPSEEK_API_KEY",
        attribution={"model_config_id": 7, "billing_provider": "openai"},
        role_attributions={
            "executor-agent": {"model_config_id": 8, "billing_provider": "deepseek"},
            "verifier-agent": {"model_config_id": 9, "billing_provider": "dashscope"},
        },
    )
    recorder.begin("test")
    recorder.on_event(_ReplyStart(reply_id="r-chat", name="assistant"))
    recorder.on_event(_ModelStart("gpt-4.1-mini"))
    recorder.on_event(_ModelEnd(reply_id="r-chat", input_tokens=4, output_tokens=1))
    recorder.on_event(_ReplyStart(reply_id="r-exec", name="executor-agent"))
    recorder.on_event(_ModelStart("deepseek-chat"))
    recorder.on_event(_ModelEnd(reply_id="r-exec", input_tokens=5, output_tokens=2))
    recorder.on_event(_ReplyStart(reply_id="r-verif", name="verifier-agent"))
    recorder.on_event(_ModelStart("qwen-max"))
    recorder.on_event(_ModelEnd(reply_id="r-verif", input_tokens=6, output_tokens=3))
    record = recorder.finish(0.1)

    assert [usage.model_config_id for usage in record.usages] == [7, 8, 9]
    assert [usage.billing_provider for usage in record.usages] == [
        "openai",
        "deepseek",
        "dashscope",
    ]
    assert [usage.api_key_env for usage in record.usages] == [
        "DEEPSEEK_API_KEY",
        "DEEPSEEK_API_KEY",
        "DEEPSEEK_API_KEY",
    ]
    assert record.summary["by_api_key_env"] == {"DEEPSEEK_API_KEY": 3}
    assert record.summary["api_key_env"] == "DEEPSEEK_API_KEY"

    usage = TokenUsage(
        api_key_env="DEEPSEEK_API_KEY",
        round_index=1,
        started_at="",
        ended_at="",
        input_tokens=4,
        output_tokens=1,
        cache_input_tokens=0,
        cache_creation_input_tokens=0,
    )
    assert usage.as_dict()["model_config_id"] is None
    assert usage.as_dict()["billing_provider"] == ""

    event = UsageEvent(
        model="text-embedding-v4",
        api_key_env="DASHSCOPE_API_KEY",
        tokens=3,
        time=0.1,
        phase="retrieve",
        base="kb_a",
        occurred_at="2026-12-22T10:00:00",
        model_config_id=12,
        billing_provider="dashscope",
    )
    payload = event.as_dict()
    assert payload["model_config_id"] == 12
    assert payload["billing_provider"] == "dashscope"
    assert payload["phase"] == "retrieve"
    assert payload["base"] == "kb_a"


def test_event_recorder_defaults_unregistered_reply_attribution_to_run_level(tmp_path):
    recorder = AgentEventRecorder(
        tmp_path,
        "assistant",
        api_key_env="DEEPSEEK_API_KEY",
        attribution={"model_config_id": 17, "billing_provider": "openai"},
    )
    recorder.begin("test")
    recorder.on_event(_ModelStart("gpt-4.1-mini"))
    recorder.on_event(_ModelEnd(reply_id="missing-reply", input_tokens=4, output_tokens=1))

    record = recorder.finish(0.1)

    usage = record.usages[0]
    assert usage.model_config_id == 17
    assert usage.billing_provider == "openai"
