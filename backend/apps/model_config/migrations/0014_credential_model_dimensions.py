from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("model_config", "0013_credential_model_supports_modalities"),
    ]

    operations = [
        migrations.AddField(
            model_name="aicredentialmodel",
            name="dimensions",
            field=models.PositiveIntegerField(null=True, blank=True),
        ),
        migrations.RemoveField(
            model_name="aicredentialmodel",
            name="supports_image",
        ),
        migrations.RemoveField(
            model_name="aicredentialmodel",
            name="supports_text",
        ),
    ]
