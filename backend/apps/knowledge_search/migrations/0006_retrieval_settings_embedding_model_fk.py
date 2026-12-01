import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge_search", "0005_retrieval_settings"),
        ("model_config", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="retrievalsettings",
            old_name="embedding_model_id",
            new_name="embedding_model",
        ),
        migrations.AlterField(
            model_name="retrievalsettings",
            name="embedding_model",
            field=models.ForeignKey(
                db_column="embedding_model",
                on_delete=django.db.models.deletion.PROTECT,
                related_name="retrieval_settings",
                to="model_config.aimodelconfig",
            ),
        ),
    ]
