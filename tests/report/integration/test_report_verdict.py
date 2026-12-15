from __future__ import annotations

from pathlib import Path

import pytest

from engines.ae_harness.event.record import RunRecord
from engines.ae_harness.event.report_model import build_aligned_report, build_run_report

pytestmark = [pytest.mark.integration]

_MEDIA = Path("media")

_ROLE_AGENT = {"executor": "Android-UI-执行", "verifier": "Android-UI-验收"}


def _reply(index: int, attempt: int, role: str, subject: str) -> tuple[str, dict]:
    reply_id = f"r{index}-{attempt}-{role}"
    call_id = f"c{index}-{attempt}-{role}"
    return reply_id, {
        "reply_id": reply_id,
        "agent": _ROLE_AGENT[role],
        "role": role,
        "msg": {
            "content": [
                {"type": "text", "text": f"{subject} 第 {attempt} 次"},
                {"type": "tool_call", "id": call_id, "name": "adb_tap", "input": {}},
                {"type": "tool_result", "id": call_id, "state": "SUCCESS", "output": "ok"},
            ]
        },
    }


def _doc(steps: list[dict]) -> dict:
    replies: list[dict] = []
    events: list[dict] = []
    for index, step in enumerate(steps, 1):
        for attempt in range(1, int(step.get("attempts") or 0) + 1):
            events.append(
                {
                    "type": "CUSTOM",
                    "name": "SOP_STEP_STARTED",
                    "value": {"step": step["subject"], "attempt": attempt},
                }
            )
            for role in ("executor", "verifier"):
                reply_id, reply = _reply(index, attempt, role, step["subject"])
                events.append({"type": "MODEL_CALL_START", "reply_id": reply_id})
                replies.append(reply)
    return {
        "schema": "agentscope.run/1",
        "run": {"role": "sop_bound", "agent": _ROLE_AGENT["executor"], "report_title": "UI执行"},
        "input": {"user_message": "跑一条用例"},
        "replies": replies,
        "summary": {"cost_s": 1.0, "tokens": {"input": 1, "output": 1}},
        "events": events,
        "steps": [
            {
                "index": index,
                "subject": step["subject"],
                "description": "",
                "passed": bool(step.get("passed")),
                "attempts": int(step.get("attempts") or 0),
                "message": str(step.get("message") or ""),
            }
            for index, step in enumerate(steps, 1)
        ],
    }


def _run_record(tool_state: str) -> RunRecord:
    return RunRecord(
        task="跑一条用例",
        cost_s=1.0,
        steps=[],
        events=[],
        summary={"failed": 0 if tool_state == "SUCCESS" else 1, "tool_calls": 1},
        final_text="",
        directory=Path("."),
        log_path=Path("run.jsonl"),
        html_path=Path("run.html"),
    )


def test_sop_report_verdict_follows_steps():
    passed = build_aligned_report(
        _doc(
            [
                {"subject": "启动应用", "attempts": 1, "passed": True},
                {"subject": "保存命名快照", "attempts": 2, "passed": True},
                {"subject": "删除快照", "attempts": 1, "passed": True},
            ]
        ),
        media_dir=_MEDIA,
    )
    assert passed["meta"]["ok"] is True
    assert passed["meta"]["verdict"] == "通过"
    assert [phase["name"] for phase in passed["phases"]] == ["启动应用", "保存命名快照", "删除快照"]
    assert [phase["attempt"] for phase in passed["phases"]] == [1, 2, 1]
    assert [phase["state"] for phase in passed["phases"]] == ["passed", "passed", "passed"]
    assert [check["state"] for check in passed["checks"]] == ["passed", "passed", "passed"]
    assert [step["sop_attempt"] for step in passed["steps"][:2]] == [1, 1]
    assert [block["attempt"] for block in passed["phases"][1]["blocks"]] == [1, 1, 2, 2]

    rejected = build_aligned_report(
        _doc(
            [
                {"subject": "启动应用", "attempts": 1, "passed": True},
                {"subject": "保存命名快照", "attempts": 3, "passed": False, "message": "没有交接"},
                {"subject": "删除快照", "attempts": 0, "passed": False},
                {"subject": "关闭 Govee Home", "attempts": 0, "passed": False},
            ]
        ),
        media_dir=_MEDIA,
    )
    assert rejected["meta"]["ok"] is False
    assert rejected["meta"]["verdict"] == "未通过 1 步：保存命名快照"
    assert len(rejected["phases"]) == 4
    assert [phase["state"] for phase in rejected["phases"]] == [
        "passed",
        "failed",
        "unrun",
        "unrun",
    ]
    assert [phase["count"] for phase in rejected["phases"]][2:] == [0, 0]
    assert rejected["phases"][1]["attempt"] == 3
    assert [block["attempt"] for block in rejected["phases"][1]["blocks"]] == [1, 1, 2, 2, 3, 3]
    assert rejected["phases"][2]["blocks"] == []


def test_all_unrun_steps_fail_verdict():
    report = build_aligned_report(
        _doc([{"subject": "启动应用", "attempts": 0, "passed": False}]),
        media_dir=_MEDIA,
    )

    assert report["meta"]["ok"] is False
    assert report["meta"]["verdict"] == "未完成：1 步未执行"
    assert [check["state"] for check in report["checks"]] == ["unrun"]


def test_unbound_replies_merge_into_first_step_group():
    document = _doc([{"subject": "启动应用", "attempts": 0, "passed": False}])
    document["events"] = []
    document["replies"].append(
        {
            "reply_id": "loose-reply",
            "agent": _ROLE_AGENT["executor"],
            "role": "executor",
            "msg": {"content": [{"type": "text", "text": "开始前的说明"}]},
        }
    )

    report = build_aligned_report(document, media_dir=_MEDIA)

    assert [phase["name"] for phase in report["phases"]] == ["启动应用"]
    assert "开始前的说明" in str(report["phases"][0]["blocks"])


def test_report_without_steps_keeps_tool_verdict():
    document = {
        "schema": "agentscope.run/1",
        "run": {"role": "single", "agent": "助手"},
        "input": {"user_message": "帮我看看"},
        "replies": [
            {
                "reply_id": "r1",
                "agent": "助手",
                "msg": {
                    "content": [
                        {"type": "tool_call", "id": "c1", "name": "adb_tap", "input": {}},
                        {"type": "tool_result", "id": "c1", "state": "SUCCESS", "output": "ok"},
                    ]
                },
            }
        ],
        "summary": {"cost_s": 1.0, "tokens": {"input": 1, "output": 1}},
        "events": [],
    }
    ok_report = build_aligned_report(document, media_dir=_MEDIA)
    assert ok_report["meta"]["ok"] is True
    assert ok_report["checks"] == []
    assert all("attempt" not in phase for phase in ok_report["phases"])
    assert all("attempt" not in block for phase in ok_report["phases"] for block in phase["blocks"])
    assert all("sop_step" not in step for step in ok_report["steps"])

    document["replies"][0]["msg"]["content"][1]["state"] = "ERROR"
    bad_report = build_aligned_report(document, media_dir=_MEDIA)
    assert bad_report["meta"]["ok"] is False
    assert bad_report["meta"]["verdict"] == "失败 1 次"


def test_run_report_uses_injected_verdict():
    fallback = build_run_report(_run_record("SUCCESS"), media_dir=_MEDIA)
    assert fallback["meta"]["ok"] is True

    injected = build_run_report(
        _run_record("SUCCESS"),
        media_dir=_MEDIA,
        verdict={"ok": False, "verdict": "无法完成：环境不支持", "source": "goal"},
    )
    assert injected["meta"]["ok"] is False
    assert injected["meta"]["verdict"] == "无法完成：环境不支持"
