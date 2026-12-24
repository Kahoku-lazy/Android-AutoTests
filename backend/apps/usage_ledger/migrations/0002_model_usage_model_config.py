from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("model_config", "0006_model_config_source_fk"),
        ("usage_ledger", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="modelusage",
            name="model_config",
            field=models.ForeignKey(
                blank=True,
                db_index=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="usage_records",
                to="model_config.aimodelconfig",
            ),
        ),
    ]
