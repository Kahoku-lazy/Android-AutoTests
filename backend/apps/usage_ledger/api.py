from __future__ import annotations

import uuid

from datetime import datetime
from decimal import Decimal
from typing import Any

from django.apps import apps
from django.conf import settings
from django.db import IntegrityError, OperationalError, ProgrammingError, transaction
from django.utils import timezone

from utils.logs import backend_log

from .models import ModelUsage
from .pricing import category_of, normalize_provider, price_usage


def _as_decimal(value: Any) -> Decimal:
    return Decimal(str(value or 0)).quantize(Decimal("0.00000001"))


_USAGE_STAMP = "%Y-%m-%d_%H-%M-%S.%f"

_COST_FIELDS = (
    "cost_input",
    "cost_cache",
    "cost_output",
    "cost_total",
    "pricing_status",
    "pricing_snapshot",
)


def _usage_moment(text: object) -> datetime:
    try:
        naive = datetime.strptime(str(text or ""), _USAGE_STAMP)
    except (TypeError, ValueError):
        return timezone.now()
    if settings.USE_TZ:
        return timezone.make_aware(naive, timezone.get_current_timezone())
    return naive


def record_run_usages(
    usages: list[dict],
    *,
    execution_id: str,
    model: str = "",
    source: str = "agent",
) -> int:
    written = 0
    for index, item in enumerate(usages or [], 1):
        if not isinstance(item, dict):
            continue
        round_index = item.get("round") or index
        row_model = str(item.get("model") or item.get("model_name") or model or "")
        explicit_provider = str(item.get("billing_provider") or "").strip()
        metadata = {"api_key_env": str(item.get("api_key_env") or "")}
        if explicit_provider:
            provider = explicit_provider
            config_id = item.get("model_config_id")
        else:
            provider = normalize_provider("", row_model)
            config_id = None
            metadata["attribution_source"] = "model_name_fallback"
        try:
            result = record_usage(
                event_id=f"{source}:{execution_id}:{round_index}",
                provider=provider,
                model=row_model,
                model_config_id=config_id,
                occurred_at=_usage_moment(item.get("started_at")),
                input_tokens=int(item.get("input_tokens") or 0),
                output_tokens=int(item.get("output_tokens") or 0),
                cache_input_tokens=int(item.get("cache_input_tokens") or 0),
                cache_creation_tokens=int(item.get("cache_creation_input_tokens") or 0),
                category="LLM",
                source=source,
                execution_id=execution_id,
                metadata=metadata,
            )
        except Exception:
            backend_log.exception(
                "usage ledger write failed source=%s execution=%s round=%s",
                source,
                execution_id,
                round_index,
            )
            continue
        if result is not None:
            written += 1
    return written


def _json_safe(value: Any) -> Any:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def _iso_moment(text: object) -> datetime:
    try:
        moment = datetime.fromisoformat(str(text or ""))
    except (TypeError, ValueError):
        return timezone.now()
    if moment.tzinfo is not None:
        return moment
    if settings.USE_TZ:
        return timezone.make_aware(moment, timezone.get_current_timezone())
    return moment


def record_embedding_usages(
    events: list[dict],
    *,
    execution_id: str,
    source: str = "knowledge",
) -> int:
    written = 0
    for index, item in enumerate(events or [], 1):
        if not isinstance(item, dict):
            continue
        tokens = int(item.get("tokens") or 0)
        if tokens <= 0:
            continue
        round_key = str(item.get("usage_id") or index)
        row_model = str(item.get("model") or "")
        explicit_provider = str(item.get("billing_provider") or "").strip()
        metadata = {
            "api_key_env": str(item.get("api_key_env") or ""),
            "phase": str(item.get("phase") or ""),
            "base": str(item.get("base") or ""),
        }
        if explicit_provider:
            provider = explicit_provider
            config_id = item.get("model_config_id")
        else:
            provider = normalize_provider("", row_model)
            config_id = None
            metadata["attribution_source"] = "model_name_fallback"
        try:
            result = record_usage(
                event_id=f"{source}:{execution_id}:{round_key}",
                provider=provider,
                model=row_model,
                model_config_id=config_id,
                occurred_at=_iso_moment(item.get("occurred_at")),
                input_tokens=tokens,
                output_tokens=0,
                category="Embedding",
                source=source,
                execution_id=execution_id,
                metadata=metadata,
            )
        except Exception:
            backend_log.exception(
                "embedding usage ledger write failed source=%s execution=%s",
                source,
                execution_id,
            )
            continue
        if result is not None:
            written += 1
    return written


def record_usage(
    *,
    event_id: str,
    provider: str,
    model: str,
    model_config_id: int | None = None,
    occurred_at: datetime,
    input_tokens: int = 0,
    output_tokens: int = 0,
    cache_input_tokens: int = 0,
    cache_creation_tokens: int = 0,
    characters: int = 0,
    category: str = "",
    source: str = "",
    execution_id: str = "",
    usage_id: uuid.UUID | None = None,
    metadata: dict | None = None,
    pricing_snapshot: dict | None = None,
    cost_input: Any = None,
    cost_cache: Any = None,
    cost_output: Any = None,
    cost_total: Any = None,
    pricing_status: str = "",
) -> ModelUsage | None:
    provider = normalize_provider(provider, model)
    config_id = int(model_config_id) if model_config_id not in (None, "") else None
    category = category or category_of(model, provider)
    total = max(int(input_tokens or 0), 0) + max(int(output_tokens or 0), 0)
    if cost_total is None:
        priced = price_usage(
            provider,
            model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_input_tokens=cache_input_tokens,
            cache_creation_tokens=cache_creation_tokens,
            characters=characters,
            occurred_at=occurred_at,
        )
        cost_input = priced["cost_input"]
        cost_cache = priced["cost_cache"]
        cost_output = priced["cost_output"]
        cost_total = priced["cost_total"]
        pricing_status = priced["pricing_status"]
        pricing_snapshot = priced["pricing_snapshot"]

    payload = {
        "provider": provider,
        "model_config_id": config_id,
        "category": category,
        "model": model[:80],
        "occurred_at": occurred_at,
        "input_tokens": max(int(input_tokens or 0), 0),
        "output_tokens": max(int(output_tokens or 0), 0),
        "cache_input_tokens": max(int(cache_input_tokens or 0), 0),
        "cache_creation_tokens": max(int(cache_creation_tokens or 0), 0),
        "total_tokens": total,
        "characters": max(int(characters or 0), 0),
        "cost_input": _as_decimal(cost_input),
        "cost_cache": _as_decimal(cost_cache),
        "cost_output": _as_decimal(cost_output),
        "cost_total": _as_decimal(cost_total),
        "currency": "CNY",
        "pricing_status": pricing_status or "priced",
        "pricing_snapshot": _json_safe(pricing_snapshot or {}),
        "source": source[:32],
        "execution_id": execution_id[:128],
        "metadata": _json_safe(metadata or {}),
    }

    def write_row() -> ModelUsage:
        existing = ModelUsage.objects.filter(event_id=event_id[:180]).first()
        if existing is not None:
            for field, value in payload.items():
                setattr(existing, field, value)
            existing.save()
            return existing
        return ModelUsage.objects.create(
            usage_id=usage_id or uuid.uuid4(),
            event_id=event_id[:180],
            **payload,
        )

    try:
        with transaction.atomic():
            if config_id is not None:
                model_config_model = apps.get_model("model_config", "AICredentialModel")
                if not model_config_model.objects.filter(pk=config_id).exists():
                    payload["model_config_id"] = None
                    failed_metadata = dict(payload.get("metadata") or {})
                    failed_metadata["stale_model_config_id"] = config_id
                    payload["metadata"] = failed_metadata
                    config_id = None
            return write_row()
    except (OperationalError, ProgrammingError):
        return None
    except IntegrityError:
        if config_id is None:
            return None
        try:
            model_config_model = apps.get_model("model_config", "AICredentialModel")
            still_exists = model_config_model.objects.filter(pk=config_id).exists()
        except (OperationalError, ProgrammingError):
            return None
        if still_exists:
            return None
        payload["model_config_id"] = None
        failed_metadata = dict(payload.get("metadata") or {})
        failed_metadata["stale_model_config_id"] = config_id
        payload["metadata"] = failed_metadata
        try:
            with transaction.atomic():
                return write_row()
        except (IntegrityError, OperationalError, ProgrammingError):
            return None


def record_voice_event(
    payload: dict,
    session_id: str,
    user_id: str = "",
    *,
    source: str = "voice",
    model_config_id: int | None = None,
) -> ModelUsage | None:
    kind = str(payload.get("event") or "")
    provider = normalize_provider(
        str(payload.get("provider") or ""),
        str(payload.get("model") or ""),
    )
    model = str(payload.get("model") or "")
    if not model:
        model = "qwen3.5-omni-plus-realtime" if provider == "dashscope" else "deepseek-flash"
    category = str(payload.get("category") or "")
    if not category:
        if kind == "asr_usage":
            category = "ASR"
        elif kind == "tts_usage":
            category = "TTS"
        elif kind == "embedding_usage":
            category = "Embedding"
    usage_id_text = str(payload.get("usage_id") or uuid.uuid4().hex)
    try:
        usage_id = uuid.UUID(usage_id_text)
    except ValueError:
        usage_id = uuid.uuid4()
        payload["usage_id"] = usage_id.hex
    reply_id = str(payload.get("reply_id") or "unknown")
    event_id = f"{source}:{session_id}:{reply_id}:{kind}:{usage_id.hex}"
    occurred_at = timezone.now()
    return record_usage(
        event_id=event_id,
        provider=provider,
        model=model,
        model_config_id=model_config_id,
        occurred_at=occurred_at,
        input_tokens=int(
            payload.get("input_tokens")
            or (payload.get("tokens") if kind == "embedding_usage" else 0)
            or 0,
        ),
        output_tokens=int(payload.get("output_tokens") or 0),
        cache_input_tokens=int(payload.get("cache_input_tokens") or 0),
        cache_creation_tokens=int(payload.get("cache_creation_input_tokens") or 0),
        characters=int(payload.get("characters") or 0),
        category=category,
        source=source,
        execution_id=session_id,
        usage_id=usage_id,
        metadata={
            "kind": kind,
            "reply_id": reply_id,
            "user_id": user_id,
        },
    )


def recalculate_usage_costs(
    *,
    provider: str = "",
    source: str = "",
    batch_size: int = 500,
    dry_run: bool = False,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "scanned": 0,
        "changed": 0,
        "cost_before": Decimal("0.00000000"),
        "cost_after": Decimal("0.00000000"),
        "dry_run": dry_run,
    }
    rows = ModelUsage.objects.all()
    if provider:
        rows = rows.filter(provider=normalize_provider(provider))
    if source:
        rows = rows.filter(source=source)
    size = max(int(batch_size or 1), 1)
    last_id = None
    while True:
        page = rows.order_by("usage_id")
        if last_id is not None:
            page = page.filter(usage_id__gt=last_id)
        chunk = list(page[:size])
        if not chunk:
            break
        changed: list[ModelUsage] = []
        for row in chunk:
            before = _as_decimal(row.cost_total)
            priced = price_usage(
                row.provider,
                row.model,
                input_tokens=row.input_tokens,
                output_tokens=row.output_tokens,
                cache_input_tokens=row.cache_input_tokens,
                cache_creation_tokens=row.cache_creation_tokens,
                characters=row.characters,
                occurred_at=row.occurred_at,
            )
            after = _as_decimal(priced["cost_total"])
            snapshot = _json_safe(priced["pricing_snapshot"])
            result["scanned"] += 1
            result["cost_before"] += before
            result["cost_after"] += after
            if (
                _as_decimal(row.cost_input) == _as_decimal(priced["cost_input"])
                and _as_decimal(row.cost_cache) == _as_decimal(priced["cost_cache"])
                and _as_decimal(row.cost_output) == _as_decimal(priced["cost_output"])
                and before == after
                and row.pricing_status == priced["pricing_status"]
                and (row.pricing_snapshot or {}) == snapshot
            ):
                continue
            row.cost_input = _as_decimal(priced["cost_input"])
            row.cost_cache = _as_decimal(priced["cost_cache"])
            row.cost_output = _as_decimal(priced["cost_output"])
            row.cost_total = after
            row.pricing_status = priced["pricing_status"]
            row.pricing_snapshot = snapshot
            changed.append(row)
        if changed:
            result["changed"] += len(changed)
            if not dry_run:
                ModelUsage.objects.bulk_update(changed, _COST_FIELDS)
        last_id = chunk[-1].usage_id
    return result


def summarize_execution_cost(execution_id: str, source: str = "task") -> tuple[dict, list[str]]:
    from decimal import Decimal

    rows = ModelUsage.objects.filter(execution_id=str(execution_id), source=source)
    totals = {
        "cost_input": Decimal("0"),
        "cost_cache": Decimal("0"),
        "cost_output": Decimal("0"),
        "cost_total": Decimal("0"),
    }
    notes: list[str] = []
    for row in rows:
        if row.pricing_status == "unpriced":
            notes.append(f"第 {row.event_id} 次调用未计价")
            continue
        totals["cost_input"] += row.cost_input
        totals["cost_cache"] += row.cost_cache
        totals["cost_output"] += row.cost_output
        totals["cost_total"] += row.cost_total
    return totals, notes
