from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db import OperationalError, ProgrammingError
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate, TruncHour
from django.utils import timezone

from backend.apps.task_list.case_identity import case_identity_label
from backend.apps.task_list.models import Task
from backend.apps.usage_ledger.models import ModelUsage
from backend.apps.usage_ledger.rates import DISPLAY_FX_DATE, DISPLAY_FX_USD_CNY
from backend.models.constants import TaskKind


def _task_qs(user_id):
    if not user_id:
        return Task.objects.none()
    return Task.objects.filter(task_kind=TaskKind.ASSISTANT_SOP)


def _ledger_qs():
    return ModelUsage.objects.all()


def _priced(qs):
    return qs.exclude(pricing_status="unpriced")


_PRICED = ~Q(pricing_status="unpriced")
_UNPRICED = Q(pricing_status="unpriced")
_EMPTY_TOTALS = {
    "in_t": 0,
    "out_t": 0,
    "hit_t": 0,
    "cost_t": 0.0,
    "in_d": 0,
    "out_d": 0,
    "hit_d": 0,
    "cost_d": 0.0,
    "unpriced_t": 0,
    "unpriced_d": 0,
}


def _usage_totals(today_start) -> dict:
    today_q = Q(occurred_at__gte=today_start)
    try:
        row = _ledger_qs().aggregate(
            in_t=Sum("input_tokens", filter=_PRICED),
            out_t=Sum("output_tokens", filter=_PRICED),
            hit_t=Sum("cache_input_tokens", filter=_PRICED),
            cost_t=Sum("cost_total", filter=_PRICED),
            in_d=Sum("input_tokens", filter=_PRICED & today_q),
            out_d=Sum("output_tokens", filter=_PRICED & today_q),
            hit_d=Sum("cache_input_tokens", filter=_PRICED & today_q),
            cost_d=Sum("cost_total", filter=_PRICED & today_q),
            unpriced_in_t=Sum("input_tokens", filter=_UNPRICED),
            unpriced_out_t=Sum("output_tokens", filter=_UNPRICED),
            unpriced_in_d=Sum("input_tokens", filter=_UNPRICED & today_q),
            unpriced_out_d=Sum("output_tokens", filter=_UNPRICED & today_q),
        )
    except (OperationalError, ProgrammingError):
        return dict(_EMPTY_TOTALS)
    return {
        "in_t": int(row["in_t"] or 0),
        "out_t": int(row["out_t"] or 0),
        "hit_t": int(row["hit_t"] or 0),
        "cost_t": _money(row["cost_t"]),
        "in_d": int(row["in_d"] or 0),
        "out_d": int(row["out_d"] or 0),
        "hit_d": int(row["hit_d"] or 0),
        "cost_d": _money(row["cost_d"]),
        "unpriced_t": int(row["unpriced_in_t"] or 0) + int(row["unpriced_out_t"] or 0),
        "unpriced_d": int(row["unpriced_in_d"] or 0) + int(row["unpriced_out_d"] or 0),
    }


def _money(value) -> float:
    amount = Decimal(value or 0).quantize(Decimal("0.00000001"))
    return float(amount)


def ai_usage_stats(tasks):
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    counts = tasks
    totals = _usage_totals(today_start)

    task_total = counts["total"]
    task_today = counts["today"]

    in_t, out_t = totals["in_t"], totals["out_t"]
    in_d, out_d = totals["in_d"], totals["out_d"]
    hit_t, hit_d = totals["hit_t"], totals["hit_d"]

    def rate(hit, inp):
        return round(hit / inp * 100, 1) if inp else 0.0

    def avg(inp, out, cnt):
        return int((inp + out) / cnt) if cnt else 0

    return {
        "task_count": {"today": task_today, "total": task_total},
        "input_tokens": {"today": in_d, "total": in_t},
        "output_tokens": {"today": out_d, "total": out_t},
        "total_tokens": {"today": in_d + out_d, "total": in_t + out_t},
        "cache_hit_tokens": {"today": hit_d, "total": hit_t},
        "cache_hit_rate": {"today": rate(hit_d, in_d), "total": rate(hit_t, in_t)},
        "avg_tokens_per_task": {
            "today": avg(in_d, out_d, task_today),
            "total": avg(in_t, out_t, task_total),
        },
        "deepseek_cost": {"today": totals["cost_d"], "total": totals["cost_t"]},
        "unpriced_tokens": {"today": totals["unpriced_d"], "total": totals["unpriced_t"]},
        "display_fx": {"date": DISPLAY_FX_DATE, "usd_cny": str(DISPLAY_FX_USD_CNY)},
    }


_SERIES_LIMIT = 5


def _bucket_series(rows, days, start_date, key_name):
    buckets = {}
    for row in rows:
        stat_date = row["stat_date"]
        if hasattr(stat_date, "date"):
            stat_date = stat_date.date()
        idx = (stat_date - start_date).days
        if not 0 <= idx < days:
            continue
        name = str(row.get(key_name) or "未命名")
        bucket = buckets.setdefault(name, {"tokens": [0] * days, "cost": [0.0] * days})
        bucket["tokens"][idx] += int(row["inp"] or 0) + int(row["out"] or 0)
        bucket["cost"][idx] = _money(Decimal(bucket["cost"][idx]) + Decimal(row["spent"] or 0))
    ranked = sorted(buckets.items(), key=lambda item: sum(item[1]["tokens"]), reverse=True)
    visible = ranked[:_SERIES_LIMIT]
    rest = ranked[_SERIES_LIMIT:]
    if rest:
        other = {"tokens": [0] * days, "cost": [0.0] * days}
        for _name, bucket in rest:
            for index in range(days):
                other["tokens"][index] += bucket["tokens"][index]
                other["cost"][index] = _money(
                    Decimal(other["cost"][index]) + Decimal(bucket["cost"][index])
                )
        visible.append(("其他", other))
    return [
        {"name": name, "tokens": bucket["tokens"], "cost": bucket["cost"]}
        for name, bucket in visible
    ]


def _daily_rows(start_date):
    start_at = datetime.combine(start_date, time.min)
    qs = _priced(_ledger_qs()).filter(occurred_at__gte=start_at)
    return (
        qs.annotate(stat_date=TruncDate("occurred_at"))
        .values("model", "stat_date")
        .annotate(
            inp=Sum("input_tokens"),
            out=Sum("output_tokens"),
            hit=Sum("cache_input_tokens"),
            spent=Sum("cost_total"),
        )
    )


def ai_daily_series(user_id, days=7):
    first_day = (timezone.now() - timedelta(days=days - 1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    labels = [
        (timezone.now() - timedelta(days=days - 1 - i)).strftime("%m/%d") for i in range(days)
    ]

    total_tokens = [0] * days
    cache_tokens = [0] * days
    cost = [0.0] * days
    start_date = first_day.date()
    try:
        rows = list(
            _priced(_ledger_qs())
            .filter(occurred_at__gte=first_day)
            .annotate(stat_date=TruncDate("occurred_at"))
            .values("model", "stat_date")
            .annotate(
                inp=Sum("input_tokens"),
                out=Sum("output_tokens"),
                hit=Sum("cache_input_tokens"),
                spent=Sum("cost_total"),
            )
        )
        for row in rows:
            stat_date = row["stat_date"]
            if hasattr(stat_date, "date"):
                stat_date = stat_date.date()
            idx = (stat_date - start_date).days
            if not 0 <= idx < days:
                continue
            total_tokens[idx] += int(row["inp"] or 0) + int(row["out"] or 0)
            cache_tokens[idx] += int(row["hit"] or 0)
            cost[idx] = _money(Decimal(cost[idx]) + Decimal(row["spent"] or 0))
        by_model = _bucket_series(rows, days, start_date, "model")
    except (OperationalError, ProgrammingError):
        by_model = []

    return {
        "labels": labels,
        "total_tokens": total_tokens,
        "cache_tokens": cache_tokens,
        "deepseek_cost": cost,
        "by_model": by_model,
    }


_HOURS_PER_DAY = 24


def ai_today_usage_slots(user_id, now=None):
    now = now or timezone.now()
    now_hour = min(24.0, round(now.hour + now.minute / 60 + now.second / 3600, 2))
    today = now.date()
    today_start = datetime.combine(today, time.min)
    tomorrow_start = today_start + timedelta(days=1)
    hourly_tokens = [0] * _HOURS_PER_DAY
    hourly_cost = [Decimal(0)] * _HOURS_PER_DAY
    try:
        rows = (
            _priced(_ledger_qs())
            .filter(occurred_at__gte=today_start, occurred_at__lt=tomorrow_start)
            .annotate(stat_hour=TruncHour("occurred_at"))
            .values("stat_hour")
            .annotate(
                inp=Sum("input_tokens"),
                out=Sum("output_tokens"),
                spent=Sum("cost_total"),
            )
        )
        for row in rows:
            moment = row["stat_hour"]
            hour = moment.hour if hasattr(moment, "hour") else int(moment or 0)
            if not 0 <= hour < _HOURS_PER_DAY:
                continue
            hourly_tokens[hour] += int(row["inp"] or 0) + int(row["out"] or 0)
            hourly_cost[hour] += Decimal(row["spent"] or 0)
    except (OperationalError, ProgrammingError):
        pass

    tokens = []
    cost = []
    current = None
    for hour in range(_HOURS_PER_DAY):
        if hour + 1 <= now_hour:
            tokens.append(hourly_tokens[hour])
            cost.append(_money(hourly_cost[hour]))
            continue
        tokens.append(None)
        cost.append(None)
        if hour < now_hour < hour + 1:
            current = {
                "hour": now_hour,
                "tokens": hourly_tokens[hour],
                "cost": _money(hourly_cost[hour]),
            }

    return {
        "tokens": tokens,
        "cost": cost,
        "current": current,
    }


_TASK_SUCCESS = ("completed", "success")
_TASK_FAILED = ("failed",)


def _panel_status(raw: str) -> str:
    key = (raw or "").lower()
    if key in _TASK_SUCCESS:
        return "success"
    if key in _TASK_FAILED:
        return "failed"
    if key in ("running", "interrupted", "cancelled"):
        return key
    return "idle"


def _day_labels(days: int):
    first_day = (timezone.now() - timedelta(days=days - 1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    labels = [
        (timezone.now() - timedelta(days=days - 1 - i)).strftime("%m/%d") for i in range(days)
    ]
    return first_day, labels


def ai_task_daily_execution(user_id, days=7):
    first_day, labels = _day_labels(days)
    success = [0] * days
    failed = [0] * days
    start_date = first_day.date()
    try:
        rows = (
            _task_qs(user_id)
            .filter(created_at__gte=first_day)
            .annotate(stat_date=TruncDate("created_at"))
            .values("stat_date", "status")
            .annotate(count=Count("id"))
        )
    except (OperationalError, ProgrammingError):
        return {"labels": labels, "success": success, "failed": failed}

    for row in rows:
        stat_date = row["stat_date"]
        if hasattr(stat_date, "date"):
            stat_date = stat_date.date()
        idx = (stat_date - start_date).days
        if not 0 <= idx < days:
            continue
        key = str(row["status"] or "").lower()
        count = int(row["count"] or 0)
        if key in _TASK_SUCCESS:
            success[idx] += count
        elif key in _TASK_FAILED:
            failed[idx] += count
    return {"labels": labels, "success": success, "failed": failed}


def ai_task_execution_summary(user_id):
    qs = _task_qs(user_id)
    try:
        row = qs.aggregate(
            passed=Count("id", filter=Q(status__in=_TASK_SUCCESS)),
            failed=Count("id", filter=Q(status__in=_TASK_FAILED)),
        )
    except (OperationalError, ProgrammingError):
        return {"passed": 0, "failed": 0}
    return {"passed": int(row["passed"] or 0), "failed": int(row["failed"] or 0)}


def ai_recent_tasks(user_id, limit=8):
    try:
        rows = list(
            _task_qs(user_id)
            .order_by("-created_at")
            .only("id", "title", "goal", "status", "created_at", "case_identity")[:limit]
        )
    except (OperationalError, ProgrammingError):
        return []

    items = []
    for t in rows:
        created = t.created_at.strftime("%Y-%m-%d %H:%M") if t.created_at else ""
        items.append(
            {
                "id": t.id,
                "title": t.title or t.goal or "未命名任务",
                "case_label": case_identity_label(t.case_identity),
                "status": _panel_status(t.status),
                "time": created,
            }
        )
    return items


_ACTIVITY_WINDOW = 100


def platform_activities(user_id, *, limit=10, offset=0):
    items = []

    try:
        tasks = list(
            _task_qs(user_id)
            .order_by("-created_at")
            .only("title", "goal", "status", "created_at")[:_ACTIVITY_WINDOW]
        )
    except (OperationalError, ProgrammingError):
        tasks = []
    for t in tasks:
        title = t.title or t.goal or "未命名任务"
        created = t.created_at.strftime("%Y-%m-%d %H:%M") if t.created_at else ""
        items.append(
            {
                "type": "run",
                "action": f"助手任务: {title}",
                "detail": f"状态: {_panel_status(t.status)}",
                "time": created,
            }
        )

    return items[offset : offset + limit]
