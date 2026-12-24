from __future__ import annotations

import time

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agentscope.pipeline import GoalPipeline

from engines.ae_harness.agents.messages import user_message
from engines.ae_harness.event import (
    AgentEventRecorder,
    RunRecord,
    write_run_document,
)

__all__ = ["GoalResult", "run_goal"]

DEFAULT_LOG_DIR = Path(__file__).resolve().parents[1] / "logs"

_VERDICT_TEXT = {"pass": "通过", "fail": "未通过", "impossible": "无法完成"}
_MESSAGE_LIMIT = 120


def _shrink_message(text: str) -> str:
    clean = " ".join(str(text or "").split())
    return clean if len(clean) <= _MESSAGE_LIMIT else clean[:_MESSAGE_LIMIT] + "…"


@dataclass
class GoalResult:
    passed: bool
    verdict: str
    message: str
    record: RunRecord | None = None


async def run_goal(
    executor: Any,
    verifier: Any,
    task: str,
    *,
    max_iters: int = 3,
    max_retries: int = 3,
    log_dir: Path | None = None,
    role: str = "goal",
    api_key_env: str = "",
    attribution: dict | None = None,
    role_attributions: dict[str, dict] | None = None,
    observations: list | None = None,
) -> GoalResult:
    pipeline = GoalPipeline(
        executor=executor,
        verifier=verifier,
        max_iters=max_iters,
        max_retries=max_retries,
    )
    recorder = AgentEventRecorder(
        log_dir if log_dir is not None else DEFAULT_LOG_DIR,
        role,
        api_key_env=api_key_env,
        attribution=attribution,
        role_attributions=role_attributions,
        observations=observations,
    )
    recorder.begin(task)
    begin = time.perf_counter()
    verdict, message = "", ""
    async for event in pipeline.reply_stream(user_message(task)):
        recorder.on_event(event)
        output = getattr(event, "structured_output", None)
        if isinstance(output, dict) and output.get("result") in {"pass", "fail", "impossible"}:
            verdict = str(output["result"])
            message = str(output.get("message") or "")
    record = recorder.finish(round(time.perf_counter() - begin, 2))
    injected = None
    if verdict:
        ok = verdict == "pass"
        text = _VERDICT_TEXT.get(verdict, verdict)
        if message:
            text = f"{text}：{_shrink_message(message)}"
        injected = {"ok": ok, "verdict": text, "source": "goal"}
    write_run_document(record, verdict=injected)
    return GoalResult(passed=verdict == "pass", verdict=verdict, message=message, record=record)
