from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0093_backfill_assistant_agent_fields"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="aiassistant",
            name="role_id",
        ),
        migrations.DeleteModel(
            name="AIRoleKind",
        ),
        migrations.DeleteModel(
            name="AIRole",
        ),
    ]
