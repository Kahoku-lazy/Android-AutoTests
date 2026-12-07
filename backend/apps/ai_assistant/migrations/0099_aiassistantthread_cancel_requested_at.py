from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0098_aiassistantmessage_assistant_id_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="aiassistantthread",
            name="cancel_requested_at",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
    ]
