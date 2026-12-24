from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("model_config", "0004_credential_sources"),
    ]

    operations = [
        migrations.AddField(
            model_name="aimodelsource",
            name="api_key_encrypted",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AddField(
            model_name="aimodelsource",
            name="api_key_hint",
            field=models.CharField(blank=True, default="", max_length=8),
        ),
    ]
