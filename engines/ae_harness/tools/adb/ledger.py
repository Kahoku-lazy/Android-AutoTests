from __future__ import annotations

import contextvars
import time

__all__ = ["record_action", "reset_ledger"]

_LEDGER: contextvars.ContextVar[list | None] = contextvars.ContextVar(
    "adb_action_ledger", default=None
)
_MAX_ENTRIES = 40
_MAX_REPEAT_ROWS = 5


def reset_ledger() -> None:
    _LEDGER.set([])


def _entries() -> list:
    entries = _LEDGER.get()
    if entries is None:
        entries = []
        _LEDGER.set(entries)
    return entries


def record_action(tool: str, coords: tuple[float, ...]) -> dict:
    key = tuple(round(float(value), 4) for value in coords)
    entries = _entries()
    count = 1 + sum(1 for item in entries if item["tool"] == tool and item["coords"] == key)
    entries.append(
        {
            "tool": tool,
            "coords": key,
            "count": count,
            "at": round(time.time(), 3),
        }
    )
    del entries[:-_MAX_ENTRIES]
    result: dict = {}
    if count >= 2:
        result["repeat_count"] = count
        result["warning"] = (
            f"同一位置 {key} 已用 {tool} 操作 {count} 次；若页面无变化请换入口或收起浮层，"
            "不要重复点击同一坐标"
        )
    repeats = [item for item in entries if item["count"] >= 2]
    if repeats:
        result["repeated_actions"] = [
            {
                "tool": item["tool"],
                "coords": list(item["coords"]),
                "count": item["count"],
            }
            for item in repeats[-_MAX_REPEAT_ROWS:]
        ]
    return result
