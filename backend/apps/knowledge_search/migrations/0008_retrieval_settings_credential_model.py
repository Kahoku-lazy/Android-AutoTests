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


def move_embedding_model(apps, schema_editor):
    Settings = apps.get_model("knowledge_search", "RetrievalSettings")
    CredentialModel = apps.get_model("model_config", "AICredentialModel")
    mapping = _legacy_mapping(CredentialModel)
    for row in Settings.objects.all().order_by("id"):
        mapped_id = mapping.get(int(row.embedding_model_id))
        if not mapped_id:
            row.delete()
            continue
        row.credential_model_id = mapped_id
        row.save(update_fields=["credential_model"])


class Migration(migrations.Migration):

    dependencies = [
        ("knowledge_search", "0007_delete_ksevalquery_delete_ksevalrun"),
        ("model_config", "0015_migrate_legacy_models"),
    ]

    operations = [
        migrations.AddField(
            model_name="retrievalsettings",
            name="credential_model",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="migrating_retrieval_settings",
                to="model_config.aicredentialmodel",
            ),
        ),
        migrations.RunPython(move_embedding_model, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="retrievalsettings",
            name="embedding_model",
        ),
        migrations.RenameField(
            model_name="retrievalsettings",
            old_name="credential_model",
            new_name="embedding_model",
        ),
        migrations.AlterField(
            model_name="retrievalsettings",
            name="embedding_model",
            field=models.ForeignKey(
                db_column="embedding_model",
                on_delete=django.db.models.deletion.PROTECT,
                related_name="knowledge_retrieval_settings",
                to="model_config.aicredentialmodel",
            ),
        ),
    ]
