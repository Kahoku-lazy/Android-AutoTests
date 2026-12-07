import asyncio
import importlib
import json

import pytest

from agentscope.event import TextBlockDeltaEvent, TextBlockEndEvent, TextBlockStartEvent

from backend.apps.ai_assistant.services import assistant_threads

pytestmark = pytest.mark.integration


class FakeModel:
    model = "fake-model"


class FakeToolkit:
    async def get_tool_schemas(self):
        return []


class FakeAgent:
    name = "assistant"
    model = FakeModel()
    toolkit = FakeToolkit()

    async def reply_stream(self, message):
        if False:
            yield message


def test_turn_writes_report_artifacts(monkeypatch, tmp_path):
    reports = importlib.import_module("engines.backend_bridge.reports")
    monkeypatch.setattr(reports, "ASSISTANT_LOG_ROOT", tmp_path)

    holder: dict[str, str] = {}
    reply, report_id, usages, model = asyncio.run(
        assistant_threads._reply(
            FakeAgent(),
            "你好",
            assistant_id="A-ART",
            thread_id="thread-art-01",
            snapshot={"provider": "deepseek", "model_name": "fake-model"},
            observer=None,
            report_holder=holder,
        )
    )

    root = tmp_path / "A-ART" / "thread-art-01"
    names = sorted(path.name for path in root.rglob("*") if path.is_file())

    assert reply == ""
    assert holder["report_id"] == report_id
    assert report_id
    assert model == "fake-model"
    assert usages == []
    assert any(name.endswith(".report.json") for name in names), names
    assert not any(name.endswith(".html") for name in names), names
    assert any(name.endswith(".raw.jsonl") for name in names), names
    assert any(name.endswith(".aligned.json") for name in names), names
    assert any(name.endswith(".jsonl") and not name.endswith(".raw.jsonl") for name in names), names


class StreamingAgent(FakeAgent):
    async def reply_stream(self, message):
        yield TextBlockStartEvent(reply_id="r1", block_id="b1")
        yield TextBlockDeltaEvent(reply_id="r1", block_id="b1", delta="流式")
        yield TextBlockEndEvent(reply_id="r1", block_id="b1", text="流式")


def test_turn_writes_stream_jsonl(monkeypatch, tmp_path):
    reports = importlib.import_module("engines.backend_bridge.reports")
    monkeypatch.setattr(reports, "ASSISTANT_LOG_ROOT", tmp_path)

    asyncio.run(
        assistant_threads._reply(
            StreamingAgent(),
            "你好",
            assistant_id="A-STREAM",
            thread_id="thread-stream-01",
            snapshot={"provider": "deepseek", "model_name": "fake-model"},
        )
    )

    stream_files = list((tmp_path / "A-STREAM" / "thread-stream-01").rglob("stream.jsonl"))
    assert len(stream_files) == 1
    rows = [json.loads(line) for line in stream_files[0].read_text(encoding="utf-8").splitlines()]
    assert any(row["t"] == "delta" and row["text"] == "流式" for row in rows)
    assert rows[-1]["t"] == "done"
    assert rows[-1]["status"] == "done"
