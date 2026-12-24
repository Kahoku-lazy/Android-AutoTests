from __future__ import annotations

import inspect
import time

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from agentscope.message import UserMsg
from agentscope.sop import SOP, SOPEngine, SOPStep

from engines.ae_harness.event import (
    AgentEventRecorder,
    HtmlReportRenderer,
    RunRecord,
    write_run_document,
)

from .spec import SopSpec

__all__ = ["SopResult", "StepOutcome", "build_sop", "run_sop"]

DEFAULT_LOG_DIR = Path(__file__).resolve().parents[2] / "logs"


@dataclass
class StepOutcome:
    subject: str
    passed: bool
    attempts: int
    message: str = ""
    expected: str = ""


@dataclass
class SopResult:
    phase: str
    steps: list[StepOutcome] = field(default_factory=list)
    record: RunRecord | None = None


def build_sop(
    executor: Any,
    verifier: Any,
    spec: SopSpec,
    *,
    step_roles: list[tuple[Any, Any]] | None = None,
) -> SOP:
    pairs = list(step_roles) if step_roles is not None else []
    return SOP(
        name=spec.name,
        description=spec.description,
        steps=[
            SOPStep(
                subject=step.subject,
                description=step.description,
                executor=pairs[index][0] if index < len(pairs) else executor,
                verifier=pairs[index][1] if index < len(pairs) else verifier,
                max_attempts=step.max_attempts,
            )
            for index, step in enumerate(spec.steps)
        ],
    )


def _collect_schemas(agents: list[Any]) -> dict[str, dict]:
    schemas: dict[str, dict] = {}
    for agent in agents:
        toolkit = getattr(agent, "toolkit", None)
        if toolkit is None:
            continue
        for item in getattr(toolkit, "_tools", {}).values():
            name = getattr(item, "name", "")
            schema = getattr(item, "input_schema", None)
            if name and isinstance(schema, dict):
                schemas[name] = {"name": name, "parameters": schema}
    return schemas


async def _gather_schemas(agents: list[Any]) -> dict[str, dict]:
    schemas: dict[str, dict] = {}
    for agent in agents:
        toolkit = getattr(agent, "toolkit", None)
        if toolkit is None:
            continue
        getter = getattr(toolkit, "get_tool_schemas", None)
        if getter is None:
            continue
        try:
            items = await getter()
        except Exception:  # noqa: BLE001 - 取不到就不展示，不影响主流程
            continue
        for item in items:
            function = item.get("function") if isinstance(item, dict) else None
            if isinstance(function, dict) and function.get("name"):
                schemas[function["name"]] = function
    return schemas or _collect_schemas(agents)


async def run_sop(
    executor: Any,
    verifier: Any,
    spec: SopSpec,
    *,
    log_dir: Path | None = None,
    role: str = "sop",
    renderer: HtmlReportRenderer | None = None,
    render_report: bool = True,
    on_begin: Callable[[AgentEventRecorder], None] | None = None,
    on_event: Callable[[Any], None] | None = None,
    on_observation: Callable[[Any], None] | None = None,
    api_key_env: str = "",
    role_api_keys: dict[str, str] | None = None,
    role_models: dict[str, str] | None = None,
    attribution: dict | None = None,
    role_attributions: dict[str, dict] | None = None,
    observations: list | None = None,
    step_roles_factory: Callable[[int], Any] | None = None,
) -> SopResult:
    target_dir = log_dir if log_dir is not None else DEFAULT_LOG_DIR
    step_roles = [(executor, verifier)]
    if step_roles_factory is not None:
        for index in range(1, len(spec.steps)):
            pair = step_roles_factory(index)
            if inspect.isawaitable(pair):
                pair = await pair
            step_executor, step_verifier = pair
            step_roles.append((step_executor, step_verifier))
    sop = build_sop(executor, verifier, spec, step_roles=step_roles)
    engine = SOPEngine(sop)

    recorder = AgentEventRecorder(
        target_dir,
        role,
        api_key_env=api_key_env,
        role_api_keys=role_api_keys,
        role_models=role_models,
        attribution=attribution,
        role_attributions=role_attributions,
        sop_roles={
            str(getattr(executor, "name", "") or ""): "executor",
            str(getattr(verifier, "name", "") or ""): "verifier",
        },
        observations=observations,
        observation_sink=on_observation,
    )
    recorder.begin(
        spec.task or spec.name,
        schemas=await _gather_schemas([executor, verifier]),
        sop_steps=[
            {"subject": step.subject, "description": step.description} for step in spec.steps
        ],
    )
    if on_begin is not None:
        on_begin(recorder)

    begin = time.perf_counter()
    async for event in engine.reply_stream(UserMsg(name="user", content=spec.task or spec.name)):
        recorder.on_event(event)
        if on_event is not None:
            on_event(event)
    cost_s = round(time.perf_counter() - begin, 2)
    record = recorder.finish(cost_s)

    if render_report:
        painter = renderer or HtmlReportRenderer()
        painter.save(record)
        write_run_document(record)

    outcomes: list[StepOutcome] = []
    for step, state in zip(spec.steps, engine.state.steps):
        verdicts = getattr(state, "verifications", []) or []
        last = verdicts[-1] if verdicts else None
        outcomes.append(
            StepOutcome(
                subject=step.subject,
                passed=bool(last and last.passed),
                attempts=len(verdicts),
                message=(last.message if last else ""),
                expected=step.description,
            )
        )

    return SopResult(phase=str(engine.phase), steps=outcomes, record=record)
