import django.db.models.deletion
from django.db import migrations, models


def _legacy_mapping(CredentialModel):
    mapping = {}
    for row in CredentialModel.objects.all():
        metadata = row.metadata if isinstance(row.metadata, dict) else {}
        legacy_id = metadata.get("legacy_model_config_id")
        if legacy_id:
            mapping[int(legacy_id)] = row.id
    return mapping


def move_usage_models(apps, schema_editor):
    ModelUsage = apps.get_model("usage_ledger", "ModelUsage")
    CredentialModel = apps.get_model("model_config", "AICredentialModel")
    mapping = _legacy_mapping(CredentialModel)
    for row in ModelUsage.objects.exclude(model_config_id=None).order_by("created_at", "usage_id"):
        mapped_id = mapping.get(int(row.model_config_id))
        if mapped_id:
            row.credential_model_id = mapped_id
            row.save(update_fields=["credential_model"])


class Migration(migrations.Migration):

    dependencies = [
        ("usage_ledger", "0002_model_usage_model_config"),
        ("model_config", "0015_migrate_legacy_models"),
    ]

    operations = [
        migrations.AddField(
            model_name="modelusage",
            name="credential_model",
            field=models.ForeignKey(
                blank=True,
                db_index=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="migrating_usage_records",
                to="model_config.aicredentialmodel",
            ),
        ),
        migrations.RunPython(move_usage_models, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="modelusage",
            name="model_config",
        ),
        migrations.RenameField(
            model_name="modelusage",
            old_name="credential_model",
            new_name="model_config",
        ),
        migrations.AlterField(
            model_name="modelusage",
            name="model_config",
            field=models.ForeignKey(
                blank=True,
                db_index=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="usage_records",
                to="model_config.aicredentialmodel",
            ),
        ),
    ]
