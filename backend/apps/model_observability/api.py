from __future__ import annotations

from .models import ModelCallRecord

__all__ = ["record_model_call"]


def record_model_call(payload: dict) -> ModelCallRecord:
    call_id = str(payload.get("call_id") or "")[:64]
    if not call_id:
        raise ValueError("调用记录缺少 call_id")
    record, _ = ModelCallRecord.objects.get_or_create(
        call_id=call_id,
        defaults={
            "occurred_at": payload["occurred_at"],
            "ended_at": payload.get("ended_at"),
            "duration_us": int(payload.get("duration_us") or 0),
            "model_config_id": payload.get("model_config_id"),
            "provider": str(payload.get("provider") or "")[:32],
            "model": str(payload.get("model") or "")[:100],
            "model_class": str(payload.get("model_class") or "")[:40],
            "is_stream": bool(payload.get("is_stream")),
            "input_tokens": int(payload.get("input_tokens") or 0),
            "output_tokens": int(payload.get("output_tokens") or 0),
            "cache_input_tokens": int(payload.get("cache_input_tokens") or 0),
            "cache_creation_input_tokens": int(payload.get("cache_creation_input_tokens") or 0),
            "input_modalities": dict(payload.get("input_modalities") or {}),
            "image_degraded": bool(payload.get("image_degraded")),
            "session_id": str(payload.get("session_id") or "")[:64],
            "error": str(payload.get("error") or "")[:200],
        },
    )
    return record
