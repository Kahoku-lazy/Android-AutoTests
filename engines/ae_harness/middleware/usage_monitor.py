from __future__ import annotations

import asyncio
import inspect
import time

from dataclasses import dataclass
from datetime import datetime

from agentscope.message import DataBlock, TextBlock, ThinkingBlock
from agentscope.middleware import MiddlewareBase

__all__ = [
    "UsageMonitorMiddleware",
    "classify_modalities",
    "set_usage_sink",
    "usage_monitor_enabled",
]

_SINK = None


def set_usage_sink(sink) -> None:
    global _SINK
    _SINK = sink


def usage_monitor_enabled() -> bool:
    return _SINK is not None


def classify_modalities(messages: list) -> dict[str, int]:
    counts = {"text": 0, "image": 0, "audio": 0, "video": 0, "file": 0, "thinking": 0}
    for msg in messages or []:
        for block in getattr(msg, "content", []) or []:
            if isinstance(block, TextBlock):
                counts["text"] += 1
            elif isinstance(block, ThinkingBlock):
                counts["thinking"] += 1
            elif isinstance(block, DataBlock):
                media = str(getattr(getattr(block, "source", None), "media_type", "") or "")
                family = media.split("/")[0]
                counts[family if family in {"image", "audio", "video"} else "file"] += 1
    return counts


@dataclass(frozen=True)
class _UsageSnapshot:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_input_tokens: int = 0
    cache_creation_input_tokens: int = 0


def _snapshot(usage) -> _UsageSnapshot:
    if usage is None:
        return _UsageSnapshot()
    return _UsageSnapshot(
        input_tokens=int(getattr(usage, "input_tokens", 0) or 0),
        output_tokens=int(getattr(usage, "output_tokens", 0) or 0),
        cache_input_tokens=int(getattr(usage, "cache_input_tokens", 0) or 0),
        cache_creation_input_tokens=int(getattr(usage, "cache_creation_input_tokens", 0) or 0),
    )


def _model_ref(model) -> tuple[int | None, str, str]:
    ref = getattr(model, "platform_ref", None) or {}
    provider = str(ref.get("provider") or "")
    if not provider:
        provider = (
            type(getattr(model, "credential", object())).__name__.replace("Credential", "").lower()
        )
    model_class = str(ref.get("model_class") or type(model).__name__)
    return ref.get("model_config_id"), provider, model_class


def _emit(sink, agent, model, counts, usage, start_ns, error) -> None:
    try:
        ended_ns = time.time_ns()
        config_id, provider, model_class = _model_ref(model)
        record = {
            "call_id": f"{start_ns}",
            "occurred_at": datetime.fromtimestamp(start_ns / 1e9),
            "ended_at": datetime.fromtimestamp(ended_ns / 1e9),
            "duration_us": (ended_ns - start_ns) // 1000,
            "model_config_id": config_id,
            "provider": provider,
            "model": str(getattr(model, "model", "") or ""),
            "model_class": model_class,
            "is_stream": bool(getattr(model, "stream", False)),
            "input_modalities": counts,
            "session_id": str(getattr(getattr(agent, "state", None), "session_id", "") or ""),
            "error": "" if error is None else f"{type(error).__name__}: {error}"[:200],
            **_snapshot(usage).__dict__,
        }
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            sink(record)
            return
        loop.run_in_executor(None, sink, record)
    except Exception:  # noqa: BLE001 - 监控失败不得影响主流程
        return


class UsageMonitorMiddleware(MiddlewareBase):
    async def on_model_call(self, agent, input_kwargs, next_handler):
        sink = _SINK
        if sink is None:
            return await next_handler(**input_kwargs)
        start_ns = time.time_ns()
        model = input_kwargs.get("current_model")
        counts = classify_modalities(input_kwargs.get("messages") or [])
        usage = None
        try:
            result = await next_handler(**input_kwargs)
            if inspect.isasyncgen(result):

                async def wrapped():
                    nonlocal usage
                    try:
                        async for chunk in result:
                            if getattr(chunk, "usage", None) is not None:
                                usage = chunk.usage
                            yield chunk
                    finally:
                        _emit(sink, agent, model, counts, usage, start_ns, None)

                return wrapped()
            usage = getattr(result, "usage", None)
            _emit(sink, agent, model, counts, usage, start_ns, None)
            return result
        except Exception as exc:
            _emit(sink, agent, model, counts, usage, start_ns, exc)
            raise
