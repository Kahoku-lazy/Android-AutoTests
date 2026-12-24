from __future__ import annotations

__all__ = ["billing_provider_from_credential_type", "provider_from_credential_type"]


def provider_from_credential_type(credential_type: str) -> str:
    value = str(credential_type or "").strip()
    suffix = "_credential"
    return value[: -len(suffix)] if value.endswith(suffix) else value


def billing_provider_from_credential_type(credential_type: str) -> str:
    provider = provider_from_credential_type(credential_type).strip().lower()
    if provider in {"deepseek", "dashscope", "openai"}:
        return provider
    return "other"
