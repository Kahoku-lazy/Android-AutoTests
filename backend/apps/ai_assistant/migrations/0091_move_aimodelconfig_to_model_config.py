import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0090_aiassistantthread_heartbeat_at_and_more"),
        ("model_config", "0001_initial"),
        ("knowledge_search", "0005_retrieval_settings"),
    ]

    operations = [
        migrations.AlterField(
            model_name="airole",
            name="model_config",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="roles",
                to="model_config.aimodelconfig",
            ),
        ),
        migrations.AlterField(
            model_name="modelusegrant",
            name="model_config",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="use_grants",
                to="model_config.aimodelconfig",
            ),
        ),
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(name="AIModelConfig"),
            ],
            database_operations=[],
        ),
    ]
