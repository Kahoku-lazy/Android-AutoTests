import json
import threading

from pathlib import Path


class TurnStream:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()
        self._seq = 0
        path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = path.open("a", encoding="utf-8")

    def emit(self, kind: str, **payload: object) -> None:
        with self._lock:
            self._seq += 1
            row = {"seq": self._seq, "t": kind, **payload}
            try:
                self._handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                self._handle.flush()
            except OSError:
                pass

    def finish(self, status: str, **payload: object) -> None:
        self.emit("done", status=status, **payload)
        with self._lock:
            try:
                self._handle.close()
            except OSError:
                pass


def _thread_root(thread) -> Path:
    from engines.backend_bridge.reports import ASSISTANT_LOG_ROOT

    return ASSISTANT_LOG_ROOT / thread.assistant_id / thread.thread_id


def latest_stream(thread) -> Path | None:
    root = _thread_root(thread)
    if not root.exists():
        return None
    paths = list(root.glob("*/stream.jsonl"))
    if not paths:
        return None
    return max(paths, key=lambda item: item.stat().st_mtime)


def read_stream(thread, after: int = 0) -> tuple[list[dict], int]:
    path = latest_stream(thread)
    if path is None:
        return [], 0
    rows: list[dict] = []
    last: dict = {}
    seq = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.endswith("\n"):
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            last = row
            value = int(row.get("seq") or 0)
            seq = max(seq, value)
            if value > after:
                rows.append(row)
    if str(getattr(thread, "status", "")) == "running" and last.get("t") == "done":
        return [], 0
    return rows, seq
