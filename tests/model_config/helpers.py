from __future__ import annotations

from backend.apps.model_config.models import AICredentialModel, AIModelCredential

_PROTOCOLS = {
    "deepseek": ("deepseek", "deepseek_chat", "https://api.deepseek.com"),
    "dashscope": (
        "dashscope",
        "dashscope_chat",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    ),
    "openai": ("openai_compatible", "openai_chat", "https://gateway.example.test/v1"),
    "anthropic": ("anthropic", "anthropic_chat", "https://api.anthropic.com"),
    "gemini": ("gemini", "gemini_chat", "https://generativelanguage.googleapis.com"),
    "ollama": ("ollama", "ollama_chat", "http://127.0.0.1:11434"),
}


def make_credential(
    name: str = "DEEPSEEK",
    *,
    protocol: str = "deepseek",
    base_url: str | None = None,
    api_key_encrypted: str = "",
):
    protocol_name, _, default_url = _PROTOCOLS[protocol]
    credential, _ = AIModelCredential.objects.get_or_create(
        name=name,
        defaults={
            "api_protocol": protocol_name,
            "base_url": base_url or default_url,
            "api_key_encrypted": api_key_encrypted,
        },
    )
    return credential


def make_chat_model(
    model_id: str = "deepseek-flash",
    *,
    protocol: str = "deepseek",
    credential_name: str | None = None,
    model_class: str | None = None,
    base_url: str | None = None,
):
    protocol_name, default_class, _ = _PROTOCOLS[protocol]
    credential = make_credential(
        credential_name or protocol.upper(),
        protocol=protocol,
        base_url=base_url,
    )
    model, _ = AICredentialModel.objects.get_or_create(
        credential=credential,
        model_id=model_id,
        defaults={
            "model_kind": "chat",
            "model_class": model_class or default_class,
            "dimensions": None,
        },
    )
    return model


def make_embedding_model(
    model_id: str = "text-embedding-v4",
    *,
    protocol: str = "dashscope",
    credential_name: str | None = None,
    dimensions: int = 1024,
    base_url: str | None = None,
):
    credential = make_credential(
        credential_name or protocol.upper(),
        protocol=protocol,
        base_url=base_url,
    )
    model, _ = AICredentialModel.objects.get_or_create(
        credential=credential,
        model_id=model_id,
        defaults={
            "model_kind": "embedding",
            "model_class": "",
            "dimensions": dimensions,
        },
    )
    return model
