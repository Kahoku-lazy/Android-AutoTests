from django.db import migrations


_PROTOCOL_BY_CREDENTIAL = {
    "dashscope_credential": "dashscope",
    "deepseek_credential": "deepseek",
    "anthropic_credential": "anthropic",
    "gemini_credential": "gemini",
    "ollama_credential": "ollama",
}

_CHAT_CLASS_BY_PROTOCOL = {
    "openai_compatible": {"openai_chat", "openai_response"},
    "dashscope": {"dashscope_chat"},
    "deepseek": {"deepseek_chat"},
    "anthropic": {"anthropic_chat"},
    "gemini": {"gemini_chat"},
    "ollama": {"ollama_chat"},
}

_DEFAULT_CHAT_CLASS = {
    "openai_compatible": "openai_chat",
    "dashscope": "dashscope_chat",
    "deepseek": "deepseek_chat",
    "anthropic": "anthropic_chat",
    "gemini": "gemini_chat",
    "ollama": "ollama_chat",
}


def _protocol_for(credential_type):
    text = str(credential_type or "").strip()
    return _PROTOCOL_BY_CREDENTIAL.get(text, "openai_compatible")


def _model_class_for(protocol, model_kind, model_class):
    kind = str(model_kind or "chat").strip() or "chat"
    if kind == "embedding":
        return ""
    wanted = str(model_class or "").strip()
    if kind == "chat":
        if wanted in _CHAT_CLASS_BY_PROTOCOL[protocol]:
            return wanted
        return _DEFAULT_CHAT_CLASS[protocol]
    return wanted


def _unique_name(Credential, base, source_id):
    raw = str(base or "legacy").strip()[:64] or "legacy"
    if not Credential.objects.filter(name=raw).exists():
        return raw
    suffix = f"-legacy{source_id}"
    return f"{raw[: 64 - len(suffix)]}{suffix}"[:64]


def migrate_models(apps, schema_editor):
    Source = apps.get_model("model_config", "AIModelSource")
    Config = apps.get_model("model_config", "AIModelConfig")
    Credential = apps.get_model("model_config", "AIModelCredential")
    CredentialModel = apps.get_model("model_config", "AICredentialModel")

    source_ids = list(Config.objects.values_list("source_id", flat=True).distinct())
    mappings = {}
    for source in Source.objects.filter(pk__in=source_ids).order_by("id"):
        connection = dict(source.connection or {})
        base_url = str(connection.get("base_url") or connection.get("host") or "")
        protocol = _protocol_for(source.credential_type)
        name = _unique_name(Credential, source.name, source.id)
        credential = Credential.objects.create(
            name=name,
            api_protocol=protocol,
            base_url=base_url[:500],
            api_key_encrypted=str(source.api_key_encrypted or ""),
            api_key_hint=str(source.api_key_hint or ""),
            last_fetched_at=None,
            last_fetch_error="",
        )
        mappings[source.id] = (credential, protocol)

    for config in Config.objects.order_by("id"):
        credential, protocol = mappings[config.source_id]
        model_kind = str(config.model_kind or "chat").strip() or "chat"
        metadata = {
            "legacy_model_config_id": config.id,
            "legacy_provider": str(config.provider or ""),
            "legacy_enabled": bool(config.enabled),
        }
        if config.formatter:
            metadata["legacy_formatter"] = str(config.formatter)
        CredentialModel.objects.create(
            credential=credential,
            model_id=str(config.model_name)[:191],
            display_name=str(config.model_name)[:191],
            owned_by="",
            model_kind=model_kind[:32],
            model_class=_model_class_for(protocol, model_kind, config.model_class)[:64],
            dimensions=config.dimensions,
            metadata=metadata,
            fetched_at=config.created_at,
        )


class Migration(migrations.Migration):

    dependencies = [
        ("model_config", "0014_credential_model_dimensions"),
    ]

    operations = [
        migrations.RunPython(migrate_models, migrations.RunPython.noop),
    ]
