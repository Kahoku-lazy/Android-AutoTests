from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0097_aiassistantthread_closed_at"),
    ]

    operations = [
        migrations.AddField(
            model_name="aiassistantmessage",
            name="assistant_id",
            field=models.CharField(blank=True, default="", max_length=12),
        ),
        migrations.AddField(
            model_name="aiassistantmessage",
            name="snapshot",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
