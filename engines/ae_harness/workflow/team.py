from __future__ import annotations

import logging
import time

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from agentscope.pipeline import TeamMember, TeamPipeline

from engines.ae_harness.agents.messages import user_message
from engines.ae_harness.event import (
    AgentEventRecorder,
    RunRecord,
    write_run_document,
)

__all__ = ["TeamResult", "TeamRole", "run_team"]

logger = logging.getLogger(__name__)

DEFAULT_LOG_DIR = Path(__file__).resolve().parents[1] / "logs"


@dataclass(frozen=True)
class TeamRole:
    agent: Any
    description: str


@dataclass
class TeamResult:
    reply: str
    record: RunRecord | None = None


async def run_team(
    leader: Any,
    members: list[TeamRole],
    task: str,
    *,
    reset_members: bool = True,
    log_dir: Path | None = None,
    role: str = "team",
    api_key_env: str = "",
    attribution: dict | None = None,
    role_attributions: dict[str, dict] | None = None,
    observations: list | None = None,
    verdict_of: Callable[[str], dict] | None = None,
) -> TeamResult:
    pipeline = TeamPipeline(
        leader=leader,
        members=[TeamMember(agent=item.agent, description=item.description) for item in members],
        reset_members=reset_members,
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
    reply = ""
    async for event in pipeline.reply_stream(user_message(task)):
        recorder.on_event(event)
        text = getattr(event, "get_text_content", None)
        if callable(text):
            content = text()
            if content:
                reply = str(content)
    record = recorder.finish(round(time.perf_counter() - begin, 2))
    injected = None
    if verdict_of is not None:
        try:
            injected = verdict_of(reply)
        except Exception:  # noqa: BLE001 - 结论回调失败不该毁掉报告，退回工具异常口径
            logger.warning("团队结论回调失败，退回工具异常口径", exc_info=True)
            injected = None
    write_run_document(record, verdict=injected)
    return TeamResult(reply=reply, record=record)
