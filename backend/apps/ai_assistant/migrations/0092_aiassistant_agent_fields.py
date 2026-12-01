import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0091_move_aimodelconfig_to_model_config"),
        ("model_config", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="aiassistant",
            name="system_prompt",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AddField(
            model_name="aiassistant",
            name="agent_kind",
            field=models.CharField(
                blank=True,
                choices=[
                    ("executor", "执行者"),
                    ("verifier", "验收者"),
                    ("planner", "规划者"),
                ],
                default="",
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name="aiassistant",
            name="model_config",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="assistants",
                to="model_config.aimodelconfig",
            ),
        ),
    ]
