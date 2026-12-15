from __future__ import annotations


def models_url(base_url: str = "") -> str:
    raw = str(base_url or "").strip().rstrip("/")
    if not raw:
        return ""
    if raw.endswith("/models"):
        return raw
    return f"{raw}/models"
