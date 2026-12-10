from __future__ import annotations

import asyncio
import inspect
import logging
import time

from dataclasses import dataclass
from datetime import datetime

from agentscope.message import DataBlock, TextBlock, ThinkingBlock, ToolResultBlock
from agentscope.middleware import MiddlewareBase

__all__ = [
    "UsageMonitorMiddleware",
    "classify_modalities",
    "set_usage_sink",
    "usage_monitor_enabled",
]

logger = logging.getLogger(__name__)

_SINK = None
_IMAGE_HINTS = ("image", "图像", "图片")
_REJECT_HINTS = (
    "not support",
    "unsupported",
    "does not support",
    "invalid",
    "do not meet",
    "does not meet",
    "不支持",
    "无法识别",
)


def set_usage_sink(sink) -> None:
    global _SINK
    _SINK = sink


def usage_monitor_enabled() -> bool:
    return _SINK is not None


def _is_image_block(block) -> bool:
    if not isinstance(block, DataBlock):
        return False
    media = str(getattr(getattr(block, "source", None), "media_type", "") or "")
    return media.startswith("image/")


def _iter_blocks(blocks):
    for block in blocks or []:
        yield block
        if isinstance(block, ToolResultBlock) and isinstance(block.output, list):
            for nested in block.output:
                yield nested


def classify_modalities(messages: list) -> dict[str, int]:
    counts = {"text": 0, "image": 0, "audio": 0, "video": 0, "file": 0, "thinking": 0}
    for msg in messages or []:
        for block in _iter_blocks(getattr(msg, "content", None)):
            if isinstance(block, TextBlock):
                counts["text"] += 1
            elif isinstance(block, ThinkingBlock):
                counts["thinking"] += 1
            elif isinstance(block, DataBlock):
                media = str(getattr(getattr(block, "source", None), "media_type", "") or "")
                family = media.split("/")[0]
                counts[family if family in {"image", "audio", "video"} else "file"] += 1
    return counts


def _looks_image_error(exc: Exception) -> bool:
    text = str(exc).lower()
    return any(hint in text for hint in _IMAGE_HINTS) and any(
        hint in text for hint in _REJECT_HINTS
    )


def _strip_blocks(blocks):
    rebuilt = []
    for block in blocks or []:
        if _is_image_block(block):
            rebuilt.append(TextBlock(text="[图片已省略：当前端点不支持图片输入]"))
        elif isinstance(block, ToolResultBlock) and isinstance(block.output, list):
            clone = block.model_copy(deep=True)
            clone.output = _strip_blocks(block.output)
            rebuilt.append(clone)
        else:
            rebuilt.append(block)
    return rebuilt


def strip_images(messages: list) -> list:
    stripped = []
    for msg in messages or []:
        content = getattr(msg, "content", None) or []
        has_image = any(_is_image_block(block) for block in _iter_blocks(content))
        if not has_image:
            stripped.append(msg)
            continue
        try:
            clone = msg.model_copy(deep=True)
            clone.content = _strip_blocks(content)
            stripped.append(clone)
        except Exception:  # noqa: BLE001 - 无法复制时保持原消息，避免破坏输入
            stripped.append(msg)
    return stripped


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


def _log_failure(future) -> None:
    try:
        if future.cancelled():
            return
        error = future.exception()
    except Exception:  # noqa: BLE001 - 回调本身不得抛出
        return
    if error is not None:
        logger.warning("model call record failed: %s", error)


def _emit(sink, agent, model, counts, usage, start_ns, error, degraded: bool = False) -> None:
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
            "image_degraded": degraded,
            "session_id": str(getattr(getattr(agent, "state", None), "session_id", "") or ""),
            "error": "" if error is None else f"{type(error).__name__}: {error}"[:200],
            **_snapshot(usage).__dict__,
        }
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            sink(record)
            return
        future = loop.run_in_executor(None, sink, record)
        if future is not None:
            future.add_done_callback(_log_failure)
    except Exception:  # noqa: BLE001 - 监控失败不得影响主流程
        logger.warning("model call record dispatch failed", exc_info=True)


class UsageMonitorMiddleware(MiddlewareBase):
    async def on_model_call(self, agent, input_kwargs, next_handler):
        sink = _SINK
        if sink is None:
            return await next_handler(**input_kwargs)
        start_ns = time.time_ns()
        model = input_kwargs.get("current_model")
        counts = classify_modalities(input_kwargs.get("messages") or [])
        degraded = False
        try:
            try:
                result = await next_handler(**input_kwargs)
            except Exception as exc:
                if not (_looks_image_error(exc) and counts.get("image")):
                    raise
                degraded = True
                retry_kwargs = dict(input_kwargs)
                retry_kwargs["messages"] = strip_images(input_kwargs.get("messages") or [])
                result = await next_handler(**retry_kwargs)
            return self._wrap(result, sink, agent, model, counts, start_ns, degraded)
        except Exception as exc:
            _emit(sink, agent, model, counts, None, start_ns, exc, degraded)
            raise

    def _wrap(self, result, sink, agent, model, counts, start_ns, degraded):
        if inspect.isasyncgen(result):
            usage = None
            error = None

            async def wrapped():
                nonlocal usage, error
                try:
                    async for chunk in result:
                        if getattr(chunk, "usage", None) is not None:
                            usage = chunk.usage
                        yield chunk
                except asyncio.CancelledError as exc:
                    error = exc
                    raise
                except Exception as exc:
                    error = exc
                    raise
                finally:
                    _emit(sink, agent, model, counts, usage, start_ns, error, degraded)

            return wrapped()
        usage = getattr(result, "usage", None)
        _emit(sink, agent, model, counts, usage, start_ns, None, degraded)
        return result
