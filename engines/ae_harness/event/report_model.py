from __future__ import annotations

import base64
import hashlib
import json
import re

from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .phase_time import annotate
from .record import RunRecord, StepRecord

__all__ = [
    "SCHEMA",
    "build_aligned_report",
    "build_run_report",
    "resolve_step_of",
    "resolve_verdict",
    "write_report",
    "write_run_document",
]

SCHEMA = "agent-report/1"

_NOTE_LIMIT = 400
_OUTPUT_LIMIT = 600

_PHASE_RE = re.compile(r"###\s*目标[：:]\s*([^\n]{1,24})")
_GOAL_LINE = re.compile(r"^[ \t]*###\s*目标[：:][^\n]*(?:\n+|$)", re.MULTILINE)
_STEP_SUFFIX = re.compile(r"\s*·\s*第\s*\d+\s*步\s*$")

_ROLE_TEXT = {"executor": "执行者", "verifier": "验收者"}

_UNGROUPED = "未分阶段"


def _shrink(value: Any, limit: int) -> str:
    text = str(value or "")
    return text if len(text) <= limit else text[:limit] + "…"


def _int(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _role_text(role: Any, agent: str = "") -> str:
    known = _ROLE_TEXT.get(str(role or ""))
    if known:
        return known
    return "验收者" if "verif" in str(agent or "").lower() else "执行者"


def _step_goal(step: dict) -> str:
    subject = str(step.get("subject") or "").strip()
    if subject and not _STEP_SUFFIX.search(subject):
        return subject
    for line in str(step.get("description") or "").splitlines():
        text = line.strip()
        if text.startswith("动作："):
            return text[len("动作：") :].strip()
    return _STEP_SUFFIX.sub("", subject).strip()


def _check(step: dict) -> dict:
    return {
        "subject": str(step.get("subject") or "").strip() or _step_goal(step),
        "description": str(step.get("description") or "").strip(),
    }


def _digest(names: list[str]) -> dict:
    counts: dict[str, int] = {}
    for name in names:
        counts[name] = counts.get(name, 0) + 1
    return {"total": len(names), "by_type": counts}


def _media_key(url: Any) -> str:
    return Path(urlparse(str(url or "")).path).name


def _save_image(media_dir: Path, index: int, payload: Any) -> tuple[str, str] | None:
    text = str(payload or "")
    raw = text.split(",", 1)[-1] if text.startswith("data:") else text
    try:
        blob = base64.b64decode(raw, validate=False)
    except (ValueError, TypeError):
        return None
    if not blob:
        return None
    png = blob[:8] == b"\x89PNG\r\n\x1a\n"
    suffix = "png" if png else "jpg"
    name = f"step{index:04d}_{hashlib.sha256(blob).hexdigest()[:8]}.{suffix}"
    media_dir.mkdir(parents=True, exist_ok=True)
    target = media_dir / name
    if not target.exists():
        target.write_bytes(blob)
    return name, "image/png" if png else "image/jpeg"


def _when(value: Any) -> datetime | None:
    text = str(value or "")
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        parsed = _parse_when(text[:26], fmt)
        if parsed is not None:
            return parsed
    return None


def _parse_when(text: str, fmt: str) -> datetime | None:
    try:
        return datetime.strptime(text, fmt)
    except ValueError:
        return None


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        return str(value)


def _block_items(block: dict) -> list[dict]:
    output = block.get("output")
    if isinstance(output, list):
        return [item for item in output if isinstance(item, dict)]
    if isinstance(output, str):
        return [{"type": "text", "text": output}]
    return []


def _result_text(block: dict) -> str:
    parts = [
        str(item.get("text") or "") for item in _block_items(block) if item.get("type") == "text"
    ]
    return "\n".join(part for part in parts if part)


def _result_images(block: dict) -> list[dict]:
    rows: list[dict] = []
    for item in _block_items(block):
        if item.get("type") != "data":
            continue
        source = item.get("source") or {}
        key = _media_key(source.get("url"))
        if key:
            rows.append({"key": key, "media_type": str(source.get("media_type") or "image/png")})
    return rows


def _state(block: dict) -> str:
    return str(block.get("state") or "").split(".")[-1].lower()


def _result_ok(state: str) -> bool:
    return state in {"success", "ok"}


def _phases(rows: list[tuple[str, str, str, str, dict]]) -> list[dict]:
    phases: list[dict] = []
    last_key = None
    for key, label, role, agent, item in rows:
        if last_key is None or last_key != key:
            phases.append({"name": label or key, "blocks": []})
            last_key = key
        blocks = phases[-1]["blocks"]
        if not blocks or (blocks[-1]["role"], blocks[-1]["agent"]) != (role, agent):
            blocks.append(
                {
                    "role": role,
                    "label": _role_text(role, agent) if (role or agent) else "",
                    "agent": agent,
                    "items": [],
                }
            )
        blocks[-1]["items"].append(item)
    return [_close_phase(phase) for phase in phases]


def _close_phase(phase: dict) -> dict:
    blocks = phase["blocks"]
    calls = sum(1 for block in blocks for item in block["items"] if item["kind"] == "tool")
    closed = {
        "name": phase["name"],
        "count": calls,
        "roles": len({block["agent"] for block in blocks if block["agent"]}),
        "blocks": blocks,
    }
    for key in ("attempt", "passed", "state"):
        if key in phase:
            closed[key] = phase[key]
    return closed


def _run_step(step: StepRecord, media_dir: Path) -> dict:
    images = []
    for payload in step.images:
        saved = _save_image(media_dir, step.index, payload)
        if saved:
            images.append({"key": saved[0], "media_type": saved[1]})
    row = {
        "index": step.index,
        "tool": str(step.tool or ""),
        "phase": str(step.phase or ""),
        "role": str(step.agent_role or ""),
        "state": str(step.state or ""),
        "input": _shrink(step.input, _OUTPUT_LIMIT),
        "output": _shrink(step.output, _OUTPUT_LIMIT),
        "note": _shrink(" ".join(str(step.note or "").split()), _NOTE_LIMIT),
        "images": images,
        "span_ms": round(float(step.span_ms or 0.0), 1),
        "round": _int(step.round_index),
    }
    if step.sop_step:
        row["sop_step"] = str(step.sop_step)
        row["sop_attempt"] = _int(step.sop_attempt)
    return row


def _run_phases(rows: list[StepRecord]) -> list[dict]:
    collected: list[tuple[str, str, str, str, dict]] = []
    for step in rows:
        key = step.sop_step or step.phase or "未分组"
        role = step.agent_role or ""
        collected.append((key, key, role, "", {"kind": "tool", "step": step.index}))
    return _phases(collected)


def _run_summary(record: RunRecord) -> dict:
    tokens = record.summary.get("tokens") or {}
    by_tool = record.summary.get("by_tool") or {}
    return {
        "cost_s": round(float(record.cost_s or 0.0), 2),
        "tool_calls": _int(record.summary.get("tool_calls")) or len(record.steps),
        "failed": _int(record.summary.get("failed")),
        "screenshots": _int(record.summary.get("screenshots")),
        "tokens": {
            "input": _int(tokens.get("input")),
            "output": _int(tokens.get("output")),
            "cache_hit": _int(tokens.get("cache_hit")),
            "total": _int(tokens.get("input")) + _int(tokens.get("output")),
        },
        "by_tool": [[str(name), _int(count)] for name, count in sorted(by_tool.items())],
    }


def build_run_report(record: RunRecord, *, media_dir: Path, verdict: dict | None = None) -> dict:
    failed = _int(record.summary.get("failed"))
    steps = [_run_step(step, media_dir) for step in record.steps]
    spans = [
        {
            "kind": "model" if span.get("kind") == "model" else "tool",
            "name": str(span.get("name") or "tool"),
            "round": _int(span.get("round")),
            "start_ms": round(float(span.get("start_ms") or 0.0), 1),
            "end_ms": round(float(span.get("end_ms") or 0.0), 1),
            "state": str(span.get("state") or ""),
            "step": _int(span.get("step")),
        }
        for span in record.spans
    ]
    phases = _run_phases(record.steps)
    annotate(phases, steps, spans)
    if verdict is None:
        ok = failed == 0
        text = "通过" if ok else f"失败 {failed} 次"
    else:
        ok = bool(verdict.get("ok"))
        text = str(verdict.get("verdict") or ("通过" if ok else "失败")).strip()
    return {
        "schema": SCHEMA,
        "meta": {
            "task": str(record.task or ""),
            "title": "",
            "verdict": text,
            "ok": ok,
            "cost_s": round(float(record.cost_s or 0.0), 2),
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "source": "run",
        },
        "summary": _run_summary(record),
        "checks": [_check(item) for item in record.sop_steps],
        "media": {"dir": media_dir.name},
        "phases": phases,
        "steps": steps,
        "spans": spans,
        "events_digest": _digest([str(row.get("event") or "") for row in record.events]),
        "final_text": str(record.final_text or ""),
    }


def _step_check(step: dict) -> dict:
    attempts = _int(step.get("attempts"))
    passed = bool(step.get("passed"))
    if attempts <= 0:
        state = "unrun"
    elif passed:
        state = "passed"
    else:
        state = "failed"
    return {
        "subject": str(step.get("subject") or "").strip() or _step_goal(step),
        "description": str(step.get("description") or "").strip(),
        "passed": passed,
        "attempts": attempts,
        "message": str(step.get("message") or "").strip(),
        "state": state,
    }


def _declared_steps(document: dict) -> list[tuple[int, str, dict]]:
    rows: list[tuple[int, str, dict]] = []
    for position, step in enumerate(document.get("steps") or [], start=1):
        if not isinstance(step, dict):
            continue
        label = _step_goal(step) or f"第 {position} 步"
        rows.append((position, label, _step_check(step)))
    return rows


def _step_index_of(document: dict) -> dict[str, int]:
    rows: dict[str, int] = {}
    for position, step in enumerate(document.get("steps") or [], start=1):
        if not isinstance(step, dict):
            continue
        subject = str(step.get("subject") or "").strip()
        if subject and subject not in rows:
            rows[subject] = position
    return rows


def resolve_step_of(document: dict) -> dict[str, tuple[int, int, str]]:
    labels = {position: label for position, label, _ in _declared_steps(document)}
    index = _step_index_of(document)
    if not index:
        return {}
    bound: dict[str, tuple[int, int, str]] = {}
    current = (0, 0)
    for event in document.get("events") or []:
        if not isinstance(event, dict):
            continue
        if event.get("type") == "CUSTOM" and str(event.get("name") or "") == "SOP_STEP_STARTED":
            value = event.get("value") if isinstance(event.get("value"), dict) else {}
            slot = index.get(str(value.get("step") or ""))
            if slot:
                current = (slot, _int(value.get("attempt")) or 1)
            continue
        reply_id = str(event.get("reply_id") or "")
        if reply_id and current[0] and reply_id not in bound:
            bound[reply_id] = (
                current[0],
                current[1],
                labels.get(current[0], f"第 {current[0]} 步"),
            )
    for position, step in enumerate(document.get("steps") or [], start=1):
        if not isinstance(step, dict):
            continue
        attempt = _int(step.get("attempts")) or 1
        label = labels.get(position, f"第 {position} 步")
        for reply_id in step.get("reply_ids") or []:
            bound.setdefault(str(reply_id), (position, attempt, label))
    return bound


def _verdict_of_checks(checks: list[dict]) -> dict:
    failed = [item for item in checks if item["state"] == "failed"]
    unrun = [item for item in checks if item["state"] == "unrun"]
    if failed:
        names = "、".join(item["subject"] for item in failed)
        return {"ok": False, "verdict": f"未通过 {len(failed)} 步：{names}", "source": "steps"}
    if unrun:
        return {"ok": False, "verdict": f"未完成：{len(unrun)} 步未执行", "source": "steps"}
    return {"ok": True, "verdict": "通过", "source": "steps"}


def resolve_verdict(document: dict, injected: dict | None = None) -> dict | None:
    run = document.get("run") if isinstance(document.get("run"), dict) else {}
    aborted = str(run.get("运行中断") or "").strip()
    if aborted:
        return {"ok": False, "verdict": f"运行中断：{aborted}", "source": "abort"}
    checks = [item for _, _, item in _declared_steps(document)]
    if checks:
        return _verdict_of_checks(checks)
    if injected:
        ok = bool(injected.get("ok"))
        text = str(injected.get("verdict") or ("通过" if ok else "失败")).strip()
        return {"ok": ok, "verdict": text, "source": str(injected.get("source") or "injected")}
    return None


def _aligned_replies(document: dict) -> list[dict]:
    rows = []
    for item in document.get("replies") or []:
        if isinstance(item, dict) and isinstance(item.get("msg"), dict):
            rows.append(item)
    return rows


def _aligned_steps(
    replies: list[dict], step_of: dict[str, tuple[int, int, str]]
) -> tuple[list[dict], dict[str, int]]:
    results: dict[str, dict] = {}
    for reply in replies:
        for block in (reply.get("msg") or {}).get("content") or []:
            if block.get("type") == "tool_result":
                results[str(block.get("id"))] = block
    steps: list[dict] = []
    call_of: dict[str, int] = {}
    for reply in replies:
        agent = str(reply.get("agent") or "")
        slot = step_of.get(str(reply.get("reply_id") or ""))
        for block in (reply.get("msg") or {}).get("content") or []:
            if block.get("type") != "tool_call":
                continue
            call_id = str(block.get("id") or "")
            result = results.get(call_id) or {}
            index = len(steps) + 1
            row = {
                "index": index,
                "tool": str(block.get("name") or "tool"),
                "phase": "",
                "role": "",
                "agent": agent,
                "state": _state(result),
                "input": _shrink(_as_text(block.get("input")), _OUTPUT_LIMIT),
                "output": _shrink(_result_text(result), _OUTPUT_LIMIT),
                "note": "",
                "images": _result_images(result),
                "span_ms": 0.0,
                "round": 0,
            }
            if slot:
                row["sop_step"] = slot[2]
                row["sop_attempt"] = slot[1]
            steps.append(row)
            if call_id:
                call_of[call_id] = index
    return steps, call_of


def _blocks(rows: list[tuple[int, str, str, dict]]) -> list[dict]:
    blocks: list[dict] = []
    for attempt, role, agent, item in rows:
        if not blocks or (
            blocks[-1]["role"],
            blocks[-1]["agent"],
            blocks[-1].get("attempt"),
        ) != (role, agent, attempt or None):
            block: dict = {
                "role": role,
                "label": _role_text(role, agent) if (role or agent) else "",
                "agent": agent,
                "items": [],
            }
            if attempt:
                block["attempt"] = attempt
            blocks.append(block)
        blocks[-1]["items"].append(item)
    return blocks


def _item_of(block: dict, text: str) -> dict:
    kind = block.get("type")
    if kind == "thinking":
        return {"kind": "thinking", "text": _shrink(block.get("thinking"), 2000)}
    if kind == "text":
        return {"kind": "text", "text": _shrink(text, 4000)}
    if kind == "hint":
        return {"kind": "hint", "text": _shrink(_hint_text(block), 600)}
    return {"kind": "misc", "type": str(kind or ""), "raw": _shrink(_as_text(block), 2000)}


def _aligned_rounds(
    replies: list[dict],
    call_of: dict[str, int],
    role_of: dict[str, str],
) -> list[dict]:
    collected: list[tuple[str, str, str, str, dict]] = []
    key, label = "", ""
    for reply in replies:
        agent = str(reply.get("agent") or "")
        role = str(role_of.get(agent) or "")
        for block in (reply.get("msg") or {}).get("content") or []:
            kind = block.get("type")
            if kind == "tool_result":
                continue
            if kind == "tool_call":
                call_index = call_of.get(str(block.get("id") or ""), 0)
                if not call_index:
                    continue
                collected.append(
                    (
                        key or _UNGROUPED,
                        label or _UNGROUPED,
                        role,
                        agent,
                        {"kind": "tool", "step": call_index},
                    )
                )
                continue
            text = ""
            if kind == "text":
                phase, remainder = _phase_of(str(block.get("text") or ""))
                if phase:
                    key = label = phase
                text = remainder
            collected.append(
                (key or _UNGROUPED, label or _UNGROUPED, role, agent, _item_of(block, text))
            )
    return _phases(collected)


def _aligned_phases(
    replies: list[dict],
    step_of: dict[str, tuple[int, int, str]],
    call_of: dict[str, int],
    role_of: dict[str, str],
    steps: list[tuple[int, str, dict]],
) -> list[dict]:
    if not steps:
        return _aligned_rounds(replies, call_of, role_of)
    grouped: dict[int, list[tuple[int, str, str, dict]]] = {}
    unbound: list[tuple[int, str, str, dict]] = []
    key = 0
    attempt = 0
    for reply in replies:
        agent = str(reply.get("agent") or "")
        role = str(role_of.get(agent) or "")
        slot = step_of.get(str(reply.get("reply_id") or ""))
        if slot:
            key, attempt = slot[0], slot[1]
        for block in (reply.get("msg") or {}).get("content") or []:
            kind = block.get("type")
            if kind == "tool_result":
                continue
            if kind == "tool_call":
                call_index = call_of.get(str(block.get("id") or ""), 0)
                if not call_index:
                    continue
                item = {"kind": "tool", "step": call_index}
            else:
                text = ""
                if kind == "text":
                    text = _GOAL_LINE.sub("", str(block.get("text") or ""), count=1).strip()
                    if not text:
                        continue
                item = _item_of(block, text)
            if key:
                grouped.setdefault(key, []).append((attempt, role, agent, item))
            else:
                unbound.append((attempt, role, agent, item))
    if unbound and steps:
        first_position = steps[0][0]
        grouped[first_position] = [*unbound, *grouped.get(first_position, [])]
    phases: list[dict] = []
    for position, label, check in steps:
        phases.append(
            _close_phase(
                {
                    "name": label,
                    "blocks": _blocks(grouped.get(position, [])),
                    "attempt": check["attempts"],
                    "passed": check["passed"],
                    "state": check["state"],
                }
            )
        )
    return phases


def _phase_of(text: str) -> tuple[str, str]:
    match = _PHASE_RE.search(text)
    if not match:
        return "", text
    return match.group(1).strip(), _PHASE_RE.sub("", text, count=1).strip()


def _hint_text(block: dict) -> str:
    hint = block.get("hint")
    if isinstance(hint, str):
        return hint
    if isinstance(hint, list):
        return "".join(str(item.get("text") or "") for item in hint if isinstance(item, dict))
    return str(hint or "")


def _aligned_summary(document: dict, replies: list[dict], steps: list[dict]) -> dict:
    summary = document.get("summary") if isinstance(document.get("summary"), dict) else {}
    tokens = summary.get("tokens") if isinstance(summary.get("tokens"), dict) else {}
    by_tool: dict[str, int] = {}
    failed = 0
    screenshots = 0
    for reply in replies:
        for block in (reply.get("msg") or {}).get("content") or []:
            kind = block.get("type")
            if kind == "tool_call":
                name = str(block.get("name") or "")
                by_tool[name] = by_tool.get(name, 0) + 1
            elif kind == "tool_result":
                if not _result_ok(_state(block)):
                    failed += 1
    for step in steps:
        screenshots += len(step.get("images") or [])
    return {
        "cost_s": round(float(summary.get("cost_s") or 0.0), 2),
        "tool_calls": len(steps),
        "failed": failed,
        "screenshots": screenshots,
        "tokens": {
            "input": _int(tokens.get("input")),
            "output": _int(tokens.get("output")),
            "cache_hit": _int(tokens.get("cache_input")) or _int(tokens.get("cache_hit")),
            "total": _int(tokens.get("input")) + _int(tokens.get("output")),
        },
        "by_tool": [[name, count] for name, count in sorted(by_tool.items())],
    }


def _aligned_spans(document: dict, call_of: dict[str, int]) -> list[dict]:
    opened: dict[str, tuple[datetime | None, int, str]] = {}
    raw: list[dict] = []
    rounds = 0
    for event in document.get("events") or []:
        if not isinstance(event, dict):
            continue
        kind = str(event.get("type") or "")
        when = _when(event.get("created_at"))
        reply_id = str(event.get("reply_id") or "")
        if kind == "MODEL_CALL_START":
            rounds += 1
            opened[f"model:{reply_id}"] = (when, rounds, str(event.get("model_name") or "model"))
        elif kind == "MODEL_CALL_END":
            start = opened.pop(f"model:{reply_id}", None)
            if start:
                raw.append(
                    {
                        "kind": "model",
                        "name": start[2],
                        "round": start[1],
                        "start": start[0],
                        "end": when,
                        "state": str(event.get("finished_reason") or ""),
                        "step": 0,
                    }
                )
        elif kind == "TOOL_RESULT_START":
            call_id = str(event.get("tool_call_id") or "")
            opened[f"tool:{call_id}"] = (
                when,
                rounds,
                str(event.get("tool_call_name") or "tool"),
            )
        elif kind == "TOOL_RESULT_END":
            call_id = str(event.get("tool_call_id") or "")
            start = opened.pop(f"tool:{call_id}", None)
            if start:
                raw.append(
                    {
                        "kind": "tool",
                        "name": start[2],
                        "round": start[1],
                        "start": start[0],
                        "end": when,
                        "state": _state(event),
                        "step": call_of.get(call_id, 0),
                    }
                )
    moments = [row["start"] for row in raw if row["start"]]
    if not moments:
        return []
    origin = min(moments)
    rows: list[dict] = []
    for row in raw:
        begin = (row["start"] - origin).total_seconds() * 1000 if row["start"] else 0.0
        end = (row["end"] - origin).total_seconds() * 1000 if row["end"] else begin
        rows.append(
            {
                "kind": row["kind"],
                "name": row["name"],
                "round": row["round"],
                "start_ms": round(begin, 1),
                "end_ms": round(max(end, begin), 1),
                "state": row["state"],
                "step": row["step"],
            }
        )
    return rows


def _aligned_meta(document: dict, run: dict, replies: list[dict]) -> dict:
    inputs = document.get("input") if isinstance(document.get("input"), dict) else {}
    summary = document.get("summary") if isinstance(document.get("summary"), dict) else {}
    failed = 0
    for reply in replies:
        for block in (reply.get("msg") or {}).get("content") or []:
            if block.get("type") == "tool_result" and not _result_ok(_state(block)):
                failed += 1
    resolved = resolve_verdict(document) or {
        "ok": failed == 0,
        "verdict": "通过" if failed == 0 else f"失败 {failed} 次",
    }
    return {
        "task": str(inputs.get("user_message") or run.get("thread_id") or ""),
        "title": str(run.get("report_title") or ""),
        "verdict": str(resolved["verdict"]),
        "ok": bool(resolved["ok"]),
        "cost_s": round(float(summary.get("cost_s") or 0.0), 2),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source": "aligned",
    }


def _final_text(replies: list[dict]) -> str:
    for reply in reversed(replies):
        for block in reversed((reply.get("msg") or {}).get("content") or []):
            if block.get("type") == "text":
                text = str(block.get("text") or "").strip()
                if text:
                    return _GOAL_LINE.sub("", text, count=1).strip() or text
    return ""


def build_aligned_report(document: dict, *, media_dir: Path) -> dict:
    replies = _aligned_replies(document)
    run = document.get("run") if isinstance(document.get("run"), dict) else {}
    role_of = {
        str(reply.get("agent") or ""): str(reply.get("role") or "")
        for reply in replies
        if reply.get("agent")
    }
    declared = _declared_steps(document)
    step_of = resolve_step_of(document)
    steps, call_of = _aligned_steps(replies, step_of)
    spans = _aligned_spans(document, call_of)
    phases = _aligned_phases(replies, step_of, call_of, role_of, declared)
    annotate(phases, steps, spans)
    return {
        "schema": SCHEMA,
        "meta": _aligned_meta(document, run, replies),
        "summary": _aligned_summary(document, replies, steps),
        "checks": [check for _, _, check in declared],
        "media": {"dir": media_dir.name},
        "phases": phases,
        "steps": steps,
        "spans": spans,
        "events_digest": _digest(
            [
                str(row.get("type") or "")
                for row in document.get("events") or []
                if isinstance(row, dict)
            ]
        ),
        "final_text": _final_text(replies),
    }


def write_run_document(
    record: RunRecord, html_path: Path | None = None, verdict: dict | None = None
) -> Path:
    base = Path(html_path) if html_path is not None else record.html_path
    target = base.with_suffix(".report.json")
    return write_report(
        build_run_report(record, media_dir=base.with_suffix(".media"), verdict=verdict), target
    )


def write_report(document: dict, path: Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(document, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    return target
