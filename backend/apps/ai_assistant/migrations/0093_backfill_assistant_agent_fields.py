from django.db import migrations


def backfill(apps, schema_editor):
    assistant_model = apps.get_model("ai_assistant", "AIAssistant")
    role_model = apps.get_model("ai_assistant", "AIRole")
    kind_model = apps.get_model("ai_assistant", "AIRoleKind")

    for card in assistant_model.objects.all().iterator():
        role = role_model.objects.filter(role_id=card.role_id).first()
        if role is None:
            assistant_model.objects.filter(pk=card.pk).update(release_state="draft")
            continue
        kind = (
            kind_model.objects.filter(role_id=role.pk)
            .values_list("kind", flat=True)
            .first()
            or ""
        )
        fields = {
            "model_config_id": role.model_config_id,
            "system_prompt": role.system_prompt or "",
            "agent_kind": kind,
        }
        if card.release_state == "published" and not role.model_config_id:
            fields["release_state"] = "draft"
        assistant_model.objects.filter(pk=card.pk).update(**fields)


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0092_aiassistant_agent_fields"),
    ]

    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
