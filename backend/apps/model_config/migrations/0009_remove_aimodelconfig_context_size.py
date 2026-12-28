from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("model_config", "0008_remove_aimodelconfig_parameters"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="aimodelconfig",
            name="context_size",
        ),
    ]
