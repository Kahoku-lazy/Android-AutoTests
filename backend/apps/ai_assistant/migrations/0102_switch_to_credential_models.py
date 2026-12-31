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


def backfill_bindings_and_grants(apps, schema_editor):
    AIAssistant = apps.get_model("ai_assistant", "AIAssistant")
    AssistantModelConfig = apps.get_model("ai_assistant", "AssistantModelConfig")
    ModelUseGrant = apps.get_model("ai_assistant", "ModelUseGrant")
    LegacyConfig = apps.get_model("model_config", "AIModelConfig")
    CredentialModel = apps.get_model("model_config", "AICredentialModel")
    mapping = _legacy_mapping(CredentialModel)

    for card in AIAssistant.objects.all().order_by("id"):
        legacy_id = getattr(card, "model_config_id", None)
        if not legacy_id or AssistantModelConfig.objects.filter(assistant_id=card.id).exists():
            continue
        mapped_id = mapping.get(int(legacy_id))
        if not mapped_id:
            continue
        legacy = LegacyConfig.objects.filter(pk=legacy_id).first()
        input_types = list(getattr(legacy, "input_types", None) or []) if legacy else []
        supports_text = any(str(item).startswith("text/") for item in input_types)
        supports_image = any(str(item).startswith("image/") for item in input_types)
        if not input_types:
            supports_text = True
        if not supports_text and not supports_image:
            supports_text = True
        AssistantModelConfig.objects.create(
            assistant_id=card.id,
            credential_model_id=mapped_id,
            parameters={},
            supports_text=supports_text,
            supports_image=supports_image,
        )

    for grant in ModelUseGrant.objects.all().order_by("id"):
        mapped_id = mapping.get(int(grant.model_config_id))
        if not mapped_id:
            grant.delete()
            continue
        grant.new_model_config_id = mapped_id
        grant.save(update_fields=["new_model_config"])


class Migration(migrations.Migration):

    dependencies = [
        ("ai_assistant", "0101_assistant_binding_capabilities"),
        ("model_config", "0015_migrate_legacy_models"),
    ]

    operations = [
        migrations.AddField(
            model_name="modelusegrant",
            name="new_model_config",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="migrating_use_grants",
                to="model_config.aicredentialmodel",
            ),
        ),
        migrations.RunPython(backfill_bindings_and_grants, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="aiassistant",
            name="model_config",
        ),
        migrations.RemoveConstraint(
            model_name="modelusegrant",
            name="uniq_ai_model_use_grant",
        ),
        migrations.RemoveField(
            model_name="modelusegrant",
            name="model_config",
        ),
        migrations.RenameField(
            model_name="modelusegrant",
            old_name="new_model_config",
            new_name="model_config",
        ),
        migrations.AlterField(
            model_name="modelusegrant",
            name="model_config",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="use_grants",
                to="model_config.aicredentialmodel",
            ),
        ),
        migrations.AddConstraint(
            model_name="modelusegrant",
            constraint=models.UniqueConstraint(
                fields=("user_id", "model_config"),
                name="uniq_ai_model_use_grant",
            ),
        ),
    ]
