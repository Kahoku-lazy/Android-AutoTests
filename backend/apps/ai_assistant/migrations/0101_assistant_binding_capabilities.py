from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ai_assistant", "0100_assistant_model_config"),
        ("model_config", "0014_credential_model_dimensions"),
    ]

    operations = [
        migrations.AddField(
            model_name="assistantmodelconfig",
            name="supports_text",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="assistantmodelconfig",
            name="supports_image",
            field=models.BooleanField(default=False),
        ),
    ]
