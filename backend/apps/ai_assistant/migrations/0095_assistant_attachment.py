import django.db.models.deletion

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0094_remove_aiassistant_role_id_delete_roles"),
    ]

    operations = [
        migrations.CreateModel(
            name="AIAssistantAttachment",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("name", models.CharField(max_length=200)),
                ("kind", models.CharField(max_length=16)),
                ("size", models.PositiveIntegerField(default=0)),
                ("stored_name", models.CharField(max_length=200)),
                ("text", models.TextField(blank=True, default="")),
                ("thumb", models.TextField(blank=True, default="")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "message",
                    models.ForeignKey(
                        blank=True,
                        db_index=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="attachments",
                        to="ai_assistant.aiassistantmessage",
                    ),
                ),
                (
                    "thread",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="attachments",
                        to="ai_assistant.aiassistantthread",
                    ),
                ),
            ],
            options={
                "verbose_name": "助手对话附件",
                "verbose_name_plural": "助手对话附件",
                "db_table": "ai_assistant_attachments",
                "ordering": ["id"],
            },
        ),
    ]
