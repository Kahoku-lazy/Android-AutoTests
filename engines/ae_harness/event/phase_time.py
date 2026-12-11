from __future__ import annotations

from typing import Any

__all__ = ["annotate"]


def _duration(span: dict[str, Any]) -> float:
    start = float(span.get("start_ms") or 0.0)
    end = float(span.get("end_ms") or 0.0)
    return max(end - start, 0.0)


def _step_to_phase(phases: list[dict]) -> dict[int, int]:
    mapping: dict[int, int] = {}
    for index, phase in enumerate(phases):
        for block in phase.get("blocks") or []:
            for item in block.get("items") or []:
                step = int(item.get("step") or 0)
                if item.get("kind") == "tool" and step:
                    mapping[step] = index
    return mapping


def _round_to_phase(spans: list[dict], step_phase: dict[int, int]) -> dict[int, int]:
    mapping: dict[int, int] = {}
    for span in spans:
        if span.get("kind") != "tool":
            continue
        phase = step_phase.get(int(span.get("step") or 0))
        if phase is None:
            continue
        mapping.setdefault(int(span.get("round") or 0), phase)
    return mapping


def annotate(phases: list[dict], steps: list[dict], spans: list[dict]) -> None:
    if not phases or not spans:
        return
    step_phase = _step_to_phase(phases)
    round_phase = _round_to_phase(spans, step_phase)
    model = [0.0] * len(phases)
    tool = [0.0] * len(phases)
    step_ms: dict[int, float] = {}
    for span in spans:
        value = _duration(span)
        if span.get("kind") == "tool":
            step = int(span.get("step") or 0)
            phase = step_phase.get(step)
            if phase is not None:
                tool[phase] += value
            if step:
                step_ms[step] = step_ms.get(step, 0.0) + value
            continue
        phase = round_phase.get(int(span.get("round") or 0))
        if phase is not None:
            model[phase] += value
    for index, phase in enumerate(phases):
        phase["model_ms"] = round(model[index], 1)
        phase["tool_ms"] = round(tool[index], 1)
    for step in steps:
        index = int(step.get("index") or 0)
        if index and not float(step.get("span_ms") or 0.0) and index in step_ms:
            step["span_ms"] = round(step_ms[index], 1)
