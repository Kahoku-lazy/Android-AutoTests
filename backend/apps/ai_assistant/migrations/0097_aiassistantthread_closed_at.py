from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistant", "0096_aiassistant_skills_aiassistantthread_user_id"),
    ]

    operations = [
        migrations.AddField(
            model_name="aiassistantthread",
            name="closed_at",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
    ]
