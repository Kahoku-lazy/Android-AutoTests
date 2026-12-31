from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("ai_assistant", "0102_switch_to_credential_models"),
    ]

    operations = [
        migrations.DeleteModel(
            name="AssistantAuthorGrant",
        ),
        migrations.DeleteModel(
            name="ModelUseGrant",
        ),
    ]
