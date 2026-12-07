from __future__ import annotations

import json

from pathlib import Path

from backend.apps.report_generator.report_inventory import build_report_inventory

__all__ = ["document_part", "media_file", "report_paths", "visible_report"]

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
    return bool(text) and text not in {".", ".."} and Path(text).name == text


def _stem(name: str) -> str:
    text = str(name or "")
    for suffix in (_DOCUMENT_SUFFIX, _LEGACY_SUFFIX):
        if text.endswith(suffix):
            return text[: -len(suffix)]
    return text


def report_paths(run: str, name: str) -> dict | None:
    if not _safe_segment(run) or not _safe_segment(name):
        return None
    root = _root()
    run_dir = (root / run).resolve()
    if run_dir.parent == root and run_dir.is_dir():
        return _sop_paths(run_dir, name)
    return _agent_paths(run, name)


def _sop_paths(run_dir: Path, name: str) -> dict | None:
    stem = _stem(name)
    if not _safe_segment(stem):
        return None
    return {
        "run_dir": run_dir,
        "document": run_dir / f"{stem}{_DOCUMENT_SUFFIX}",
        "legacy": run_dir / f"{stem}{_LEGACY_SUFFIX}",
        "record": run_dir / f"{stem}.jsonl",
        "events": run_dir / f"{stem}.events.jsonl",
        "aligned": run_dir / f"{stem}.aligned.json",
    }


def _agent_paths(thread_id: str, report_id: str) -> dict | None:
    from backend.apps.ai_assistant.models import AIAssistantThread
    from engines.backend_bridge.reports import ASSISTANT_LOG_ROOT

    thread = AIAssistantThread.objects.filter(thread_id=thread_id).first()
    if thread is None or not _safe_segment(thread.assistant_id):
        return None
    folder = (Path(ASSISTANT_LOG_ROOT) / thread.assistant_id / thread_id / report_id).resolve()
    if not folder.is_dir():
        return None
    documents = sorted(folder.glob(f"*{_DOCUMENT_SUFFIX}"))
    if not documents:
        return None
    document = documents[-1]
    stem = document.name[: -len(_DOCUMENT_SUFFIX)]
    return {
        "run_dir": folder,
        "document": document,
        "legacy": folder / f"{stem}{_LEGACY_SUFFIX}",
        "record": folder / f"{stem}.jsonl",
        "events": folder / f"{stem}.events.jsonl",
        "aligned": folder / f"{stem}.aligned.json",
    }


def visible_report(user_id: object, run: str, name: str) -> bool:
    if not user_id:
        return False
    if _visible_sop(str(user_id), run, name):
        return True
    return _visible_agent(str(user_id), run)


def _visible_sop(user_id: str, run: str, name: str) -> bool:
    stem = _stem(name)
    inventory = build_report_inventory(user_id)
    for item in inventory.get("items") or []:
        if item.get("source") != "sop":
            continue
        if str(item.get("report_run") or "") != run:
            continue
        if _stem(str(item.get("report_name") or "")) == stem:
            return True
    return False


def _visible_agent(user_id: str, thread_id: str) -> bool:
    from backend.apps.ai_assistant.models import AIAssistantThread

    thread = AIAssistantThread.objects.filter(thread_id=thread_id).first()
    if thread is None:
        return False
    owner = str(thread.user_id or "")
    return owner == user_id if owner else True


def _load(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return payload if isinstance(payload, dict) else None


def _media_dir(paths: dict, document: dict) -> Path | None:
    media = document.get("media") if isinstance(document.get("media"), dict) else {}
    name = str(media.get("dir") or "")
    if not _safe_segment(name):
        return None
    folder = (paths["run_dir"] / name).resolve()
    if folder.parent != paths["run_dir"]:
        return None
    return folder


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


def _event_source(paths: dict) -> Path:
    return paths["events"] if paths["events"].is_file() else paths["record"]


def _meta_part(paths: dict, document: dict) -> dict:
    return {
        "schema": document.get("schema", ""),
        "meta": document.get("meta") or {},
        "summary": document.get("summary") or {},
        "checks": document.get("checks") or [],
        "media": document.get("media") or {},
        "events_digest": document.get("events_digest") or {},
        "parts": {
            "report": True,
            "trace": True,
            "events": _event_source(paths).is_file(),
            "raw": True,
        },
    }


_RAW_SECTION_LIMIT = 20000


def _raw_part(paths: dict) -> dict:
    files = {"document": paths["document"].name}
    if paths["record"].is_file():
        files["record"] = paths["record"].name
    if paths["events"].is_file():
        files["events"] = paths["events"].name
    if paths["aligned"].is_file():
        files["aligned"] = paths["aligned"].name
    if paths["legacy"].is_file():
        files["legacy"] = paths["legacy"].name
    payload = _load(paths["aligned"]) or _load(paths["document"]) or {}
    if "run" in payload:
        keys = ("run", "input", "steps", "observations", "summary")
    else:
        keys = ("schema", "meta", "summary", "checks", "phases", "steps", "spans", "events_digest")
    sections: list[dict] = []
    for key in keys:
        value = payload.get(key)
        if value in (None, "", [], {}):
            continue
        text = json.dumps(value, ensure_ascii=False, indent=1, default=str)
        sections.append(
            {
                "key": key,
                "text": text[:_RAW_SECTION_LIMIT],
                "chars": len(text),
                "truncated": len(text) > _RAW_SECTION_LIMIT,
            }
        )
    return {"files": files, "sections": sections}


def document_part(
    run: str,
    name: str,
    part: str = "meta",
    *,
    cursor: str = "",
    limit: str = "",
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
        return _meta_part(paths, document)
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
    rows, next_cursor = _event_rows(_event_source(paths), offset, page)
    return {"items": rows, "cursor": next_cursor, "limit": page}
