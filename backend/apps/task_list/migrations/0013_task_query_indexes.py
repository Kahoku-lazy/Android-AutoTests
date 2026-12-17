from __future__ import annotations

import json

from django.db import migrations, models


def backfill_workflow_id(apps, schema_editor):
    Task = apps.get_model("task_list", "Task")
    rows = (
        Task.objects.filter(workflow_id__isnull=True)
        .exclude(result="")
        .values_list("pk", "result")
        .iterator()
    )
    for task_id, raw in rows:
        try:
            payload = json.loads(raw or "{}")
        except (TypeError, ValueError):
            continue
        if not isinstance(payload, dict):
            continue
        try:
            workflow_id = int(payload.get("workflow_id"))
        except (TypeError, ValueError):
            continue
        if workflow_id <= 0:
            continue
        Task.objects.filter(pk=task_id).update(workflow_id=workflow_id)


class Migration(migrations.Migration):
    dependencies = [
        ("task_list", "0012_repair_report_locator"),
    ]

    operations = [
        migrations.AddIndex(
            model_name="task",
            index=models.Index(fields=["created_by", "task_kind", "id"], name="task_owner_idx"),
        ),
        migrations.AddIndex(
            model_name="task",
            index=models.Index(fields=["device_serial", "status", "id"], name="task_dispatch_idx"),
        ),
        migrations.AddIndex(
            model_name="task",
            index=models.Index(fields=["status", "heartbeat_at"], name="task_sweep_idx"),
        ),
        migrations.AddIndex(
            model_name="task",
            index=models.Index(
                fields=["created_by", "workflow_id", "id"], name="task_workflow_idx"
            ),
        ),
        migrations.AddIndex(
            model_name="task",
            index=models.Index(
                fields=["created_by", "status", "finished_at"], name="task_report_idx"
            ),
        ),
        migrations.RunPython(backfill_workflow_id, migrations.RunPython.noop),
    ]
