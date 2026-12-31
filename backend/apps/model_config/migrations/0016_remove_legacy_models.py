from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("model_config", "0015_migrate_legacy_models"),
        ("ai_assistant", "0102_switch_to_credential_models"),
        ("knowledge_search", "0008_retrieval_settings_credential_model"),
        ("usage_ledger", "0003_model_usage_credential_model"),
    ]

    operations = [
        migrations.DeleteModel(
            name="AIModelConfig",
        ),
        migrations.DeleteModel(
            name="AIModelSource",
        ),
    ]
