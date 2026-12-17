from __future__ import annotations

import json

from functools import lru_cache
from pathlib import Path

__all__ = ["document_part", "legacy_file", "media_file", "report_paths", "visible_report"]

_PARTS = ("meta", "report", "trace", "events", "raw")
_EVENT_LIMIT_DEFAULT = 100
_EVENT_LIMIT_MAX = 200
_DOCUMENT_SUFFIX = ".report.json"
_LEGACY_SUFFIX = ".html"


def _root() -> Path:
    from engines.backend_bridge.reports import REPORT_ROOT

    return Path(REPORT_ROOT).resolve()


def _safe_segment(value: str) -> bool:
    text = str(value or "")
    return bool(text) and text not in {".", ".."} and text.isprintable() and Path(text).name == text


def _stem(name: str) -> str:
    text = str(name or "")
    for suffix in (_DOCUMENT_SUFFIX, _LEGACY_SUFFIX):
        if text.endswith(suffix):
            return text[: -len(suffix)]
    return text


def report_paths(run: str, name: str) -> dict | None:
    if not _safe_segment(run) or not _safe_segment(name):
        return None
    stem = _stem(name)
    if not _safe_segment(stem):
        return None
    root = _root()
    run_dir = (root / run).resolve()
    if run_dir.parent != root:
        return None
    return {
        "run_dir": run_dir,
        "document": run_dir / f"{stem}{_DOCUMENT_SUFFIX}",
        "legacy": run_dir / f"{stem}{_LEGACY_SUFFIX}",
        "record": run_dir / f"{stem}.jsonl",
        "aligned": run_dir / f"{stem}.aligned.json",
    }


def _cancelled_row(user_id: object, run: str, stem: str) -> dict | None:
    from backend.apps.task_list.case_identity import case_identity_label
    from backend.apps.task_list.models import Task
    from backend.models.constants import TaskStatus

    rows = Task.objects.filter(
        created_by=str(user_id),
        status=TaskStatus.CANCELLED,
        result__contains=run,
    ).order_by("-id")[:20]
    for task in rows:
        payload = _result_payload(task.result)
        if str(payload.get("report_run") or "") != run:
            continue
        if _stem(str(payload.get("report_name") or "")) != stem:
            continue
        return {
            "case_label": case_identity_label(task.case_identity),
            "task_title": task.title or "",
            "orchestration": task.orchestration or "",
            "workflow_kind": task.kind or "",
            "device": (task.device_label or task.device_serial or "").strip(),
        }
    return None


def _result_payload(raw: str) -> dict:
    try:
        payload = json.loads(raw or "{}")
    except (TypeError, ValueError):
        return {}
    return payload if isinstance(payload, dict) else {}


def _terminal_row(user_id: object, run: str, stem: str) -> dict | None:
    from backend.apps.task_list.case_identity import case_identity_label
    from backend.apps.task_list.models import Task

    rows = (
        Task.objects.filter(
            created_by=str(user_id),
            status__in=["completed", "failed", "success"],
            result__contains=run,
        )
        .only(
            "id",
            "title",
            "status",
            "orchestration",
            "kind",
            "device_serial",
            "device_label",
            "case_identity",
            "result",
        )
        .order_by("-id")[:20]
    )
    for task in rows:
        payload = _result_payload(task.result)
        if str(payload.get("report_run") or "") != run:
            continue
        if _stem(str(payload.get("report_name") or "")) != stem:
            continue
        return {
            "case_label": ""
            if task.kind == "requirement_breakdown"
            else case_identity_label(task.case_identity),
            "task_title": task.title or "",
            "orchestration": task.orchestration or "",
            "workflow_kind": task.kind or "",
            "device": ""
            if task.kind in {"case_authoring", "requirement_breakdown"}
            else (task.device_label or task.device_serial or "").strip(),
        }
    return None


def report_row(user_id: object, run: str, name: str) -> dict | None:
    if not user_id:
        return None
    try:
        int(user_id)
    except (TypeError, ValueError):
        return None
    stem = _stem(name)
    row = _terminal_row(user_id, run, stem)
    if row is not None:
        return row
    return _cancelled_row(user_id, run, stem)


def visible_report(user_id: object, run: str, name: str) -> bool:
    return report_row(user_id, run, name) is not None


@lru_cache(maxsize=32)
def _read_document(path_text: str, mtime_ns: int, size: int) -> dict | None:
    try:
        payload = json.loads(Path(path_text).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return payload if isinstance(payload, dict) else None


def _load(path: Path) -> dict | None:
    try:
        if not path.is_file():
            return None
        stat = path.stat()
    except OSError:
        return None
    return _read_document(str(path), stat.st_mtime_ns, stat.st_size)


def _media_dir(paths: dict, document: dict) -> Path | None:
    media = document.get("media") if isinstance(document.get("media"), dict) else {}
    name = str(media.get("dir") or "")
    if not _safe_segment(name):
        return None
    folder = (paths["run_dir"] / name).resolve()
    if folder.parent != paths["run_dir"]:
        return None
    return folder


def legacy_file(run: str, name: str) -> Path | None:
    paths = report_paths(run, name)
    if paths is None:
        return None
    path = paths["legacy"]
    if not path.is_file() or path.suffix.lower() != _LEGACY_SUFFIX:
        return None
    return path


def media_file(run: str, name: str, key: str) -> tuple[Path, str] | None:
    if not _safe_segment(key):
        return None
    paths = report_paths(run, name)
    if paths is None:
        return None
    document = _load(paths["document"])
    if document is None:
        return None
    folder = _media_dir(paths, document)
    if folder is None:
        return None
    target = (folder / key).resolve()
    if target.parent != folder or not target.is_file():
        return None
    suffix = target.suffix.lower()
    media_type = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
    }.get(suffix, "application/octet-stream")
    return target, media_type


def _event_rows(path: Path, cursor: int, limit: int) -> tuple[list[dict], str]:
    if not path.is_file():
        return [], ""
    rows: list[dict] = []
    has_more = False
    with path.open("r", encoding="utf-8") as handle:
        for index, line in enumerate(handle):
            if index < cursor:
                continue
            if len(rows) >= limit:
                has_more = True
                break
            try:
                row = json.loads(line)
            except ValueError:
                row = {"raw": line.rstrip("\n")}
            if isinstance(row, dict):
                rows.append(row)
            else:
                rows.append({"raw": row})
    return rows, str(cursor + len(rows)) if has_more else ""


def _case_part(row: dict | None) -> dict:
    if not row:
        return {}
    return {
        "case_label": str(row.get("case_label") or ""),
        "task_title": str(row.get("task_title") or ""),
        "orchestration": str(row.get("orchestration") or ""),
        "workflow_kind": str(row.get("workflow_kind") or ""),
        "device": str(row.get("device") or ""),
    }


def _meta_part(paths: dict, document: dict, row: dict | None = None) -> dict:
    payload = {
        "schema": document.get("schema", ""),
        "meta": document.get("meta") or {},
        "summary": document.get("summary") or {},
        "checks": document.get("checks") or [],
        "media": document.get("media") or {},
        "events_digest": document.get("events_digest") or {},
        "parts": {
            "report": True,
            "trace": True,
            "events": paths["record"].is_file(),
            "raw": True,
        },
    }
    case = _case_part(row)
    if case:
        payload["case"] = case
    return payload


def _raw_part(paths: dict) -> dict:
    names = {"document": paths["document"].name}
    if paths["record"].is_file():
        names["record"] = paths["record"].name
    if paths["aligned"].is_file():
        names["aligned"] = paths["aligned"].name
    if paths["legacy"].is_file():
        names["legacy"] = paths["legacy"].name
    return names


def document_part(
    run: str,
    name: str,
    part: str = "meta",
    *,
    cursor: str = "",
    limit: str = "",
    row: dict | None = None,
) -> dict | None:
    if part not in _PARTS:
        raise ValueError(f"未知分段：{part}")
    paths = report_paths(run, name)
    if paths is None:
        return None
    document = _load(paths["document"])
    if document is None:
        return None
    if part == "meta":
        return _meta_part(paths, document, row)
    if part == "report":
        return {"phases": document.get("phases") or [], "steps": document.get("steps") or []}
    if part == "trace":
        return {"spans": document.get("spans") or [], "steps": document.get("steps") or []}
    if part == "raw":
        return _raw_part(paths)
    try:
        offset = max(int(cursor or 0), 0)
    except (TypeError, ValueError):
        offset = 0
    try:
        page = int(limit or _EVENT_LIMIT_DEFAULT)
    except (TypeError, ValueError):
        page = _EVENT_LIMIT_DEFAULT
    page = max(1, min(page, _EVENT_LIMIT_MAX))
    rows, next_cursor = _event_rows(paths["record"], offset, page)
    return {"items": rows, "cursor": next_cursor, "limit": page}
