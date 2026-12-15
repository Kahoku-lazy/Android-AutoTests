from __future__ import annotations

import re
import shutil

from pathlib import Path

from utils.logs import backend_log

__all__ = ["clear_reports", "delete_agent_report", "delete_sop_report"]

_FILE_SUFFIXES = ("report.json", "jsonl", "raw.jsonl", "aligned.json", "html")
_MEDIA_SUFFIXES = ("report.media", "aligned.media", "raw.media")
_REPORT_SUFFIXES = (".report.json", ".html")
_RUN_DIR_RE = re.compile(r"^\d{8}_\d{6}(_\d+)?$")


def _roots() -> tuple[Path, Path]:
    from . import ASSISTANT_LOG_ROOT, REPORT_ROOT

    return Path(REPORT_ROOT).resolve(), Path(ASSISTANT_LOG_ROOT).resolve()


def _safe_segment(value: str) -> bool:
    text = str(value or "")
    return bool(text) and text not in {".", ".."} and text.isprintable() and Path(text).name == text


def _stem(name: str) -> str:
    text = str(name or "")
    for suffix in _REPORT_SUFFIXES:
        if text.endswith(suffix):
            return text[: -len(suffix)]
    return text


def _remove(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
        return
    path.unlink(missing_ok=True)


def _run_dir(run: str) -> Path:
    root, _ = _roots()
    target = (root / run).resolve()
    if target.parent != root:
        raise ValueError("报告定位非法")
    return target


def delete_sop_report(run: str, name: str) -> None:
    if not _safe_segment(run) or not _safe_segment(name):
        raise ValueError("报告定位非法")
    stem = _stem(name)
    if not _safe_segment(stem):
        raise ValueError("报告定位非法")
    folder = _run_dir(run)
    if not folder.is_dir():
        return
    for suffix in (*_FILE_SUFFIXES, *_MEDIA_SUFFIXES):
        _remove(folder / f"{stem}.{suffix}")
    if not any(folder.iterdir()):
        folder.rmdir()


def delete_agent_report(assistant_id: str, thread_id: str, report_id: str) -> None:
    if not all(_safe_segment(part) for part in (assistant_id, thread_id, report_id)):
        raise ValueError("报告定位非法")
    _, base = _roots()
    folder = (base / assistant_id / thread_id / report_id).resolve()
    if folder.parent.parent.parent != base:
        raise ValueError("报告定位非法")
    if folder.is_dir():
        shutil.rmtree(folder)


def _is_run_dir(name: str) -> bool:
    return bool(_RUN_DIR_RE.match(str(name or "")))


def clear_reports(skip: set[Path] | None = None) -> tuple[list[tuple[str, ...]], int]:
    removed: list[tuple[str, ...]] = []
    failed = 0
    protected = {path.resolve() for path in (skip or set())}
    root, base = _roots()
    if root.is_dir():
        for folder in sorted(root.iterdir()):
            if not folder.is_dir() or folder.resolve() in protected:
                continue
            if not _is_run_dir(folder.name):
                backend_log.warning("跳过非运行目录 %s", folder)
                continue
            try:
                shutil.rmtree(folder)
            except OSError as exc:
                backend_log.warning("清空报告目录失败 %s: %s", folder, exc)
                failed += 1
                continue
            removed.append((folder.name,))
    if base.is_dir():
        for folder in sorted(base.glob("*/*/*")):
            if not folder.is_dir() or folder.resolve() in protected:
                continue
            if not _is_run_dir(folder.name):
                continue
            try:
                shutil.rmtree(folder)
            except OSError as exc:
                backend_log.warning("清空智能体报告目录失败 %s: %s", folder, exc)
                failed += 1
                continue
            removed.append((folder.parent.parent.name, folder.parent.name, folder.name))
    return removed, failed
