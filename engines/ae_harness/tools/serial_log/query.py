from __future__ import annotations

import re

from collections import Counter, deque
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

__all__ = ["list_sources", "search"]

_REPO_ROOT = Path(__file__).resolve().parents[4]
_LOGS_ROOT = _REPO_ROOT / "logs"
_LOG_NAME = re.compile(r"^(?P<sku>.+)_(?P<port>\d+)\.log(?:\.(?P<rotation>\d+))?$")
_LINE_STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})")
_FULL_RE = re.compile(
    r"^(\d{4})[-/](\d{2})[-/](\d{2})[ T](\d{2}):(\d{2}):(\d{2})(?:[.,](\d{1,3}))?$"
)
_DATE_RE = re.compile(r"^(\d{4})[-/](\d{2})[-/](\d{2})$")
_CLOCK_RE = re.compile(r"^(\d{2}):(\d{2}):(\d{2})(?:[.,](\d{1,3}))?$")
_RELATIVE_RE = re.compile(r"^-(\d+)([smhd])$")
_HEX_RE = re.compile(r"0[xX][0-9a-fA-F]+")
_STAMP_TEXT_RE = re.compile(r"\d{4}[-/]\d{2}[-/]\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?")
_NUMBER_RE = re.compile(r"\d+")

_PROBE_BYTES = 16384
_MODES = ("lines", "count", "stats")
_DEFAULT_SPAN_SECONDS = 30
_MAX_SPAN_SECONDS = 3600
_DEFAULT_LIMIT = 50
_MAX_LIMIT = 200
_DEFAULT_MAX_SCAN_LINES = 200000
_DEFAULT_STATS_TOP = 10
_COUNT_MINUTE_MAX_SECONDS = 7200
_COUNT_HOUR_MAX_SECONDS = 172800
_TIME_ERROR = (
    "无法解析时间：支持 YYYY-MM-DD HH:MM:SS[,mmm]、YYYY-MM-DD HH:MM:SS.mmm、"
    "YYYY-MM-DD HH:MM:SS、YYYY/MM/DD HH:MM:SS、YYYY-MM-DD、YYYY/MM/DD、"
    "HH:MM:SS[.mmm] 与 -30m / -2h / -3d 相对写法"
)


def _tz_text() -> str:
    text = datetime.now().astimezone().strftime("%z")
    return f"{text[:3]}:{text[3:]}" if len(text) >= 5 else text


def _resolve_directory(raw: Any) -> tuple[Path | None, str, str]:
    text = str(raw or "").strip()
    if not text:
        return None, "bad_directory", "需要提供日志目录，例如 logs/serial_logs"
    candidate = Path(text)
    if candidate.is_absolute():
        return None, "bad_directory", "日志目录必须是相对仓库根目录的路径"
    if any(part == ".." for part in candidate.parts):
        return None, "bad_directory", "日志目录不能包含 .. 上跳路径"
    resolved = (_REPO_ROOT / candidate).resolve()
    root = _LOGS_ROOT.resolve()
    if resolved != root and root not in resolved.parents:
        return None, "bad_directory", "日志目录必须位于仓库 logs/ 目录内"
    if not resolved.is_dir():
        return None, "bad_directory", f"日志目录不存在或不是目录：{text}"
    return resolved, "", ""


def _stamp(dt: datetime) -> str:
    return f"{dt:%Y-%m-%d %H:%M:%S},{dt.microsecond // 1000:03d}"


def _millis(frac: str | None) -> int:
    if not frac:
        return 0
    return int(frac.ljust(3, "0")[:3])


def _parse_clock(text: str, now: datetime, *, end: bool) -> datetime | None:
    match = _FULL_RE.match(text)
    if match:
        year, month, day, hour, minute, second, frac = match.groups()
        return datetime(
            int(year),
            int(month),
            int(day),
            int(hour),
            int(minute),
            int(second),
            _millis(frac) * 1000,
        )
    match = _DATE_RE.match(text)
    if match:
        year, month, day = match.groups()
        if end:
            return datetime(int(year), int(month), int(day), 23, 59, 59, 999000)
        return datetime(int(year), int(month), int(day))
    match = _CLOCK_RE.match(text)
    if match:
        hour, minute, second, frac = match.groups()
        return datetime(
            now.year, now.month, now.day, int(hour), int(minute), int(second), _millis(frac) * 1000
        )
    return None


def _parse_when(raw: Any, now: datetime, *, end: bool) -> datetime | None:
    text = str(raw or "").strip()
    if not text:
        return None
    relative = _RELATIVE_RE.match(text)
    if relative:
        amount = int(relative.group(1))
        unit = relative.group(2)
        delta = {
            "s": timedelta(seconds=amount),
            "m": timedelta(minutes=amount),
            "h": timedelta(hours=amount),
            "d": timedelta(days=amount),
        }[unit]
        return now - delta
    try:
        parsed = _parse_clock(text, now, end=end)
    except ValueError:
        return None
    return parsed


def _stamp_of_line(line: str) -> str | None:
    match = _LINE_STAMP.match(line)
    return match.group(1) if match else None


def _message_of_line(line: str) -> str:
    parts = line.split(" - ", 3)
    if len(parts) == 4 and _stamp_of_line(parts[0]):
        return parts[3]
    stamp = _stamp_of_line(line)
    return line[len(stamp) :].lstrip(" -") if stamp else line


def _decode(raw: bytes) -> str:
    return raw.decode("utf-8", errors="replace").rstrip("\r\n")


def _probe(path: Path, *, tail: bool) -> str:
    try:
        size = path.stat().st_size
    except OSError:
        return ""
    if size <= 0:
        return ""
    try:
        with path.open("rb") as handle:
            if tail:
                handle.seek(max(0, size - _PROBE_BYTES))
                raw = handle.read()
                lines = [item for item in raw.split(b"\n") if item.strip()]
                if not lines:
                    return ""
                return _stamp_of_line(_decode(lines[-1])) or ""
            raw = handle.read(min(_PROBE_BYTES, size))
            for item in raw.split(b"\n"):
                if not item.strip():
                    continue
                stamp = _stamp_of_line(_decode(item))
                if stamp:
                    return stamp
            return ""
    except OSError:
        return ""


def _discover(directory: Path) -> list[dict]:
    groups: dict[tuple[str, int], list[Path]] = {}
    try:
        entries = list(directory.iterdir())
    except OSError:
        return []
    for item in entries:
        if not item.is_file():
            continue
        match = _LOG_NAME.match(item.name)
        if not match:
            continue
        key = (match.group("sku"), int(match.group("port")))
        groups.setdefault(key, []).append(item)
    rows: list[dict] = []
    for (sku, port), paths in sorted(groups.items()):
        bounds: list[tuple[Path, str, str, int]] = []
        for path in sorted(paths, key=lambda entry: entry.name):
            first = _probe(path, tail=False)
            last = _probe(path, tail=True)
            if not first or not last:
                continue
            try:
                size = path.stat().st_size
            except OSError:
                size = 0
            bounds.append((path, first, last, size))
        bounds.sort(key=lambda entry: (entry[1], entry[2], entry[0].name))
        rows.append({"sku": sku, "port": port, "entries": bounds})
    return rows


def _envelope(**overrides: Any) -> dict:
    base: dict[str, Any] = {
        "status": False,
        "conclusion": "",
        "sku": "",
        "ports": [],
        "range": {"start": "", "end": "", "tz": _tz_text()},
        "coverage": {"start": "", "end": "", "files": 0, "bytes": 0},
        "scanned": {"lines": 0, "files": 0},
        "matched": 0,
        "returned": 0,
        "truncated": False,
        "hits": [],
        "note": "",
    }
    base.update(overrides)
    return base


def _coverage_of(entries: list[tuple[Path, str, str, int]]) -> dict:
    if not entries:
        return {"start": "", "end": "", "files": 0, "bytes": 0}
    return {
        "start": min(item[1] for item in entries),
        "end": max(item[2] for item in entries),
        "files": len(entries),
        "bytes": sum(item[3] for item in entries),
    }


def list_sources(directory: Any) -> dict:
    resolved, conclusion, error_note = _resolve_directory(directory)
    if resolved is None:
        return _envelope(status=False, conclusion=conclusion, note=error_note)
    sources: list[dict] = []
    for row in _discover(resolved):
        coverage = _coverage_of(row["entries"])
        mtimes = []
        for path, *_ in row["entries"]:
            try:
                mtimes.append(path.stat().st_mtime)
            except OSError:
                continue  # silent-except
        last_write = ""
        if mtimes:
            last_write = datetime.fromtimestamp(max(mtimes)).strftime("%Y-%m-%d %H:%M:%S")
        sources.append(
            {
                "port": row["port"],
                "sku": row["sku"],
                "files": coverage["files"],
                "bytes": coverage["bytes"],
                "coverage": {"start": coverage["start"], "end": coverage["end"]},
                "last_write": last_write,
            }
        )
    note = "" if sources else "该目录下没有匹配 {SKU}_{port}.log 的日志文件"
    return _envelope(
        status=True,
        conclusion="ok",
        sources=sources,
        count=len(sources),
        note=note,
    )


def _coerce_int(value: Any, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _limit_of(raw: Any) -> int:
    wanted = _coerce_int(raw, _DEFAULT_LIMIT)
    if wanted <= 0:
        wanted = _DEFAULT_LIMIT
    return min(wanted, _MAX_LIMIT)


def _context_of(raw: Any) -> int:
    wanted = _coerce_int(raw, 0)
    if wanted <= 0:
        return 0
    return min(wanted, 3)


def _span_of(raw: Any) -> int:
    wanted = _coerce_int(raw, _DEFAULT_SPAN_SECONDS)
    if wanted <= 0:
        wanted = _DEFAULT_SPAN_SECONDS
    return min(wanted, _MAX_SPAN_SECONDS)


def _max_scan_of(raw: Any) -> int:
    wanted = _coerce_int(raw, _DEFAULT_MAX_SCAN_LINES)
    return wanted if wanted > 0 else _DEFAULT_MAX_SCAN_LINES


def _resolve_range(params: dict, now: datetime) -> tuple[datetime, datetime] | str:
    span = timedelta(seconds=_span_of(params.get("span_seconds")))
    start = _parse_when(params.get("start"), now, end=False)
    end = _parse_when(params.get("end"), now, end=True)
    start_raw = str(params.get("start") or "").strip()
    end_raw = str(params.get("end") or "").strip()
    if start_raw and start is None:
        return "bad_time"
    if end_raw and end is None:
        return "bad_time"
    if start is None and end is None:
        end = now
        start = end - span
    elif start is not None and end is None:
        end = start + span
    elif start is None and end is not None:
        start = end - span
    assert start is not None and end is not None
    if start > end:
        return "bad_time"
    return start, end


def _resolve_sources(specs: list[dict], sku: str, port: int) -> tuple[list[dict], str, str]:
    available = sorted({str(item.get("sku") or "") for item in specs} - {""})
    if not sku and not port:
        return [], "missing_target", "至少提供 sku 或 port 之一"
    rows = list(specs)
    if port:
        rows = [item for item in rows if _coerce_int(item.get("port"), 0) == port]
        if not rows:
            return [], "port_not_configured", f"目录中没有端口 {port} 的日志文件"
    if sku:
        wanted = sku.casefold()
        rows = [item for item in rows if str(item.get("sku") or "").casefold() == wanted]
        if not rows:
            listing = "、".join(available) if available else "（无）"
            return [], "unknown_sku", f"目录中没有 SKU {sku} 的日志；可用 SKU：{listing}"
    return rows, "", ""


def _lower_bound(handle, size: int, start: str) -> int:
    lo, hi = 0, size
    position = size
    while lo < hi:
        mid = (lo + hi) // 2
        handle.seek(mid)
        if mid > 0:
            handle.readline()
        offset = handle.tell()
        if offset >= size:
            hi = mid
            continue
        raw = handle.readline()
        stamp = _stamp_of_line(_decode(raw)) if raw else None
        if stamp is None or stamp < start:
            lo = max(handle.tell(), mid + 1)
            continue
        position = offset
        hi = mid
    return position


def _bucket_key(dt: datetime, granularity: str) -> str:
    if granularity == "minute":
        return dt.strftime("%Y-%m-%d %H:%M")
    if granularity == "hour":
        return dt.strftime("%Y-%m-%d %H:00")
    return dt.strftime("%Y-%m-%d")


def _granularity(span_seconds: float) -> str:
    if span_seconds <= _COUNT_MINUTE_MAX_SECONDS:
        return "minute"
    if span_seconds <= _COUNT_HOUR_MAX_SECONDS:
        return "hour"
    return "day"


def _template(text: str) -> str:
    value = _STAMP_TEXT_RE.sub("<time>", text)
    value = _HEX_RE.sub("<hex>", value)
    value = _NUMBER_RE.sub("<n>", value)
    return value


def _parse_stamp(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S,%f")


def _scan(
    entries: list[tuple[Path, str, str, int]],
    start: str,
    end: str,
    *,
    port: int,
    pattern: re.Pattern | None,
    exclude: re.Pattern | None,
    mode: str,
    limit: int,
    context: int,
    max_scan_lines: int,
    granularity: str,
) -> dict:
    matched = 0
    scanned_lines = 0
    scanned_files = 0
    scan_truncated = False
    records: deque[dict] = deque(maxlen=limit)
    buckets: Counter[str] = Counter()
    templates: Counter[str] = Counter()
    samples: dict[str, str] = {}
    first_hit = ""
    last_hit = ""

    for path, first_stamp, last_stamp, size in entries:
        if last_stamp < start or first_stamp > end:
            continue
        try:
            handle = path.open("rb")
        except OSError:
            continue  # silent-except
        scanned_files += 1
        try:
            with handle:
                position = 0 if first_stamp >= start else _lower_bound(handle, size, start)
                handle.seek(position)
                prev: deque[tuple[str, str]] = deque(maxlen=context)
                pending: dict | None = None
                pending_left = 0
                while not scan_truncated:
                    offset = handle.tell()
                    if offset >= size:
                        break
                    raw = handle.readline()
                    if not raw or offset + len(raw) > size:
                        break
                    line = _decode(raw)
                    stamp = _stamp_of_line(line)
                    if not stamp:
                        continue
                    if stamp < start:
                        continue
                    if stamp > end:
                        break
                    scanned_lines += 1
                    if scanned_lines > max_scan_lines:
                        scan_truncated = True
                        break
                    message = _message_of_line(line)
                    excluded = bool(exclude and exclude.search(message))
                    hit = not excluded and (pattern is None or bool(pattern.search(message)))
                    if hit:
                        matched += 1
                        if not first_hit:
                            first_hit = stamp
                        last_hit = stamp
                        if mode == "count":
                            buckets[_bucket_key(_parse_stamp(stamp), granularity)] += 1
                        elif mode == "stats":
                            key = _template(message)
                            templates[key] += 1
                            samples.setdefault(key, line.strip())
                        else:
                            record = {
                                "time": stamp,
                                "port": port,
                                "text": message,
                                "before": list(prev),
                                "after": [],
                            }
                            records.append(record)
                            pending = record
                            pending_left = context
                    elif mode == "lines" and pending is not None and pending_left > 0:
                        pending["after"].append((stamp, message))
                        pending_left -= 1
                    if mode == "lines":
                        prev.append((stamp, message))
        except OSError:
            continue  # silent-except

    return {
        "matched": matched,
        "scanned": {"lines": scanned_lines, "files": scanned_files},
        "scan_truncated": scan_truncated,
        "records": list(records),
        "buckets": buckets,
        "templates": templates,
        "samples": samples,
        "first_hit": first_hit,
        "last_hit": last_hit,
    }


def search(params: dict, directory: Any) -> dict:
    params = dict(params or {})
    sku = str(params.get("sku") or "").strip()
    resolved_dir, dir_conclusion, dir_note = _resolve_directory(directory)
    if resolved_dir is None:
        return _envelope(
            status=False,
            conclusion=dir_conclusion,
            sku=sku,
            note=dir_note,
        )
    raw_port = params.get("port")
    port = 0
    if raw_port not in (None, "", 0, "0"):
        try:
            port = int(raw_port)
        except (TypeError, ValueError):
            return _envelope(
                status=False,
                conclusion="bad_port",
                sku=sku,
                note=f"端口 {raw_port!r} 不是数字",
            )
    rows, fail_conclusion, fail_note = _resolve_sources(_discover(resolved_dir), sku, port)
    targets = sorted({_coerce_int(item.get("port"), 0) for item in rows} - {0})
    resolved_sku = sku or (str(rows[0].get("sku") or "") if rows else "")
    if fail_conclusion:
        return _envelope(
            status=False,
            conclusion=fail_conclusion,
            sku=resolved_sku,
            ports=targets,
            note=fail_note,
        )
    now = datetime.now()
    resolved = _resolve_range(params, now)
    if isinstance(resolved, str):
        return _envelope(
            status=False,
            conclusion="bad_time",
            sku=resolved_sku,
            ports=targets,
            note=_TIME_ERROR,
        )
    start_dt, end_dt = resolved
    start = _stamp(start_dt)
    end = _stamp(end_dt)
    range_payload = {"start": start, "end": end, "tz": _tz_text()}
    mode = str(params.get("mode") or "lines").strip()
    if mode not in _MODES:
        return _envelope(
            status=False,
            conclusion="bad_mode",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            note="mode 只支持 lines / count / stats",
        )
    pattern_text = str(params.get("pattern") or "")
    exclude_text = str(params.get("exclude") or "")
    flags = re.IGNORECASE if bool(params.get("ignore_case", True)) else 0
    try:
        pattern = re.compile(pattern_text, flags) if pattern_text else None
    except re.error as exc:
        return _envelope(
            status=False,
            conclusion="bad_regex",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            note=f"正则无法编译：{exc}",
        )
    try:
        exclude = re.compile(exclude_text, flags) if exclude_text else None
    except re.error as exc:
        return _envelope(
            status=False,
            conclusion="bad_regex",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            note=f"排除正则无法编译：{exc}",
        )
    if mode == "lines" and not pattern_text and (end_dt - start_dt).total_seconds() > 86400:
        return _envelope(
            status=False,
            conclusion="range_too_wide",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            note="查询区间超过 1 天且未提供 pattern；请先给 pattern，或先用 mode=count / stats 探路",
        )
    limit = _limit_of(params.get("limit"))
    context = _context_of(params.get("context"))
    max_scan_lines = _max_scan_of(params.get("max_scan_lines"))
    entries: list[tuple[Path, str, str, int]] = []
    for item in rows:
        entries.extend(item.get("entries") or [])
    coverage = _coverage_of(entries)
    if not entries:
        return _envelope(
            status=True,
            conclusion="no_coverage",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            coverage=coverage,
            note="该端口暂无日志文件，无法查询",
        )
    if end < coverage["start"]:
        return _envelope(
            status=True,
            conclusion="no_coverage",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            coverage=coverage,
            note=f"查询区间早于保留窗口；实际可用覆盖 {coverage['start']} ~ {coverage['end']}",
        )
    if start > coverage["end"]:
        return _envelope(
            status=True,
            conclusion="no_coverage",
            sku=resolved_sku,
            ports=targets,
            range=range_payload,
            coverage=coverage,
            note=f"查询区间晚于最新日志；实际可用覆盖 {coverage['start']} ~ {coverage['end']}",
        )
    notes: list[str] = []
    if start < coverage["start"] or end > coverage["end"]:
        clipped_start = max(start, coverage["start"])
        clipped_end = min(end, coverage["end"])
        notes.append(f"查询区间超出保留范围，只覆盖 {clipped_start} ~ {clipped_end}")
    granularity = _granularity((end_dt - start_dt).total_seconds())
    result = _scan_by_port(
        rows,
        start,
        end,
        pattern=pattern,
        exclude=exclude,
        mode=mode,
        limit=limit,
        context=context,
        max_scan_lines=max_scan_lines,
        granularity=granularity,
    )
    matched = result["matched"]
    truncated = result["scan_truncated"] or (mode == "lines" and matched > limit)
    if result["scan_truncated"]:
        notes.append(f"扫描行数达到上限 {max_scan_lines}，结果可能不完整")
    if mode == "lines" and matched > limit:
        notes.append(
            f"命中 {matched} 条，超过 limit={limit}，仅保留最新 {limit} 条；可加 pattern、缩小范围或提高 limit"
        )
    hits: list[dict] = []
    extra: dict[str, Any] = {}
    if mode == "lines":
        hits = result["hits"]
    elif mode == "count":
        extra["counts"] = {
            "granularity": granularity,
            "buckets": [
                {"bucket": key, "count": value} for key, value in sorted(result["buckets"].items())
            ],
            "first_hit": result["first_hit"],
            "last_hit": result["last_hit"],
        }
    else:
        extra["stats"] = {
            "templates": [
                {"template": key, "count": value, "sample": result["samples"].get(key, "")}
                for key, value in result["templates"].most_common(_DEFAULT_STATS_TOP)
            ],
            "first_hit": result["first_hit"],
            "last_hit": result["last_hit"],
        }
    conclusion = "ok" if matched else "no_match"
    envelope = _envelope(
        status=True,
        conclusion=conclusion,
        sku=resolved_sku,
        ports=targets,
        range=range_payload,
        coverage=coverage,
        scanned=result["scanned"],
        matched=matched,
        returned=len(hits) if mode == "lines" else matched,
        truncated=truncated,
        hits=hits,
        note="；".join(notes)
        if matched
        else ("；".join([*notes, "查询范围内没有命中"]) if notes else "查询范围内没有命中"),
    )
    envelope.update(extra)
    return envelope


def _scan_by_port(
    rows: list[dict],
    start: str,
    end: str,
    *,
    pattern: re.Pattern | None,
    exclude: re.Pattern | None,
    mode: str,
    limit: int,
    context: int,
    max_scan_lines: int,
    granularity: str,
) -> dict:
    matched = 0
    scanned_lines = 0
    scanned_files = 0
    scan_truncated = False
    records: list[dict] = []
    buckets: Counter[str] = Counter()
    templates: Counter[str] = Counter()
    samples: dict[str, str] = {}
    first_hit = ""
    last_hit = ""

    for item in rows:
        item_port = _coerce_int(item.get("port"), 0)
        item_entries = item.get("entries") or []
        if not item_entries:
            continue
        partial = _scan(
            item_entries,
            start,
            end,
            port=item_port,
            pattern=pattern,
            exclude=exclude,
            mode=mode,
            limit=limit,
            context=context,
            max_scan_lines=max_scan_lines - scanned_lines,
            granularity=granularity,
        )
        matched += partial["matched"]
        scanned_lines += partial["scanned"]["lines"]
        scanned_files += partial["scanned"]["files"]
        scan_truncated = scan_truncated or partial["scan_truncated"]
        buckets.update(partial["buckets"])
        templates.update(partial["templates"])
        for key, value in partial["samples"].items():
            samples.setdefault(key, value)
        stamps = [stamp for stamp in (partial["first_hit"], partial["last_hit"]) if stamp]
        if stamps:
            first_hit = min([stamp for stamp in [first_hit, *stamps] if stamp])
            last_hit = max([stamp for stamp in [last_hit, *stamps] if stamp])
        records.extend(partial["records"])
        if scan_truncated:
            break

    hits: list[dict] = []
    if mode == "lines":
        ordered = sorted(records, key=lambda item: (item["time"], item["port"]))
        ordered = ordered[-limit:]
        entries_flat: list[dict] = []
        for record in ordered:
            for stamp, text in record["before"]:
                entries_flat.append(
                    {"time": stamp, "port": record["port"], "text": text, "context": True}
                )
            entries_flat.append(
                {"time": record["time"], "port": record["port"], "text": record["text"]}
            )
            for stamp, text in record["after"]:
                entries_flat.append(
                    {"time": stamp, "port": record["port"], "text": text, "context": True}
                )
        deduped: list[dict] = []
        for entry in entries_flat:
            if deduped and (
                deduped[-1]["time"],
                deduped[-1]["port"],
                deduped[-1]["text"],
            ) == (entry["time"], entry["port"], entry["text"]):
                continue
            deduped.append(entry)
        merged: list[dict] = []
        for entry in deduped:
            if (
                merged
                and merged[-1]["time"] == entry["time"]
                and merged[-1]["port"] == entry["port"]
            ):
                merged[-1]["text"] = merged[-1]["text"] + "\n" + entry["text"]
                if not entry.get("context"):
                    merged[-1].pop("context", None)
                continue
            merged.append(dict(entry))
        merged.reverse()
        for entry in merged:
            if "context" in entry and not entry["context"]:
                entry.pop("context")
        hits = merged
    return {
        "matched": matched,
        "scanned": {"lines": scanned_lines, "files": scanned_files},
        "scan_truncated": scan_truncated,
        "buckets": buckets,
        "templates": templates,
        "samples": samples,
        "first_hit": first_hit,
        "last_hit": last_hit,
        "records": [],
        "hits": hits,
    }
