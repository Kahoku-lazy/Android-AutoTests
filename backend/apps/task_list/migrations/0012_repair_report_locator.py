from __future__ import annotations

import json

from pathlib import Path

from django.db import migrations

DOCUMENT_SUFFIX = ".report.json"

LEGACY_SUFFIX = ".html"

_TRAVERSAL = {".", ".."}


def _safe_segment(value: str) -> bool:
    text = str(value or "")
    return bool(text) and text not in _TRAVERSAL and Path(text).name == text


def _artifact(run_dir: Path, name: str) -> Path | None:
    stem = str(name or "")
    for suffix in (DOCUMENT_SUFFIX, LEGACY_SUFFIX):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    if not _safe_segment(stem):
        return None
    for suffix in (DOCUMENT_SUFFIX, LEGACY_SUFFIX):
        candidate = run_dir / f"{stem}{suffix}"
        if candidate.is_file():
            return candidate
    return None


def repair_report_locator(apps, schema_editor):
    from engines.backend_bridge.reports import REPORT_ROOT

    root = Path(REPORT_ROOT)
    Task = apps.get_model("task_list", "Task")
    for task in Task.objects.exclude(result="").only("id", "result").iterator(chunk_size=200):
        try:
            payload = json.loads(task.result or "{}")
        except (TypeError, ValueError):
            continue
        if not isinstance(payload, dict):
            continue
        run = str(payload.get("report_run") or "")
        name = str(payload.get("report_name") or "")
        if not _safe_segment(run) or not name or name.endswith(DOCUMENT_SUFFIX):
            continue
        artifact = _artifact(root / run, name)
        if artifact is None or artifact.name == name:
            continue
        payload["report_name"] = artifact.name
        payload["view_kind"] = (
            "document" if artifact.name.endswith(DOCUMENT_SUFFIX) else "legacy_html"
        )
        if payload.get("report_path"):
            payload["report_path"] = artifact.as_posix()
        Task.objects.filter(pk=task.pk).update(result=json.dumps(payload, ensure_ascii=False))


class Migration(migrations.Migration):
    dependencies = [
        ("task_list", "0011_drop_task_usage_hourly"),
    ]

    operations = [
        migrations.RunPython(repair_report_locator, migrations.RunPython.noop),
    ]
