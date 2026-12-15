from __future__ import annotations

import secrets
import threading
import time

TICKET_TTL_S = 60
MAX_OPEN_TICKETS = 200
MAX_TICKETS_PER_USER = 50
_TICKETS: dict[str, tuple[str, str, float, str]] = {}
_LOCK = threading.Lock()


class LogTicketError(Exception):
    pass


def _prune_locked(now: float) -> None:
    expired = [key for key, (_, _, expires_at, _) in _TICKETS.items() if now > expires_at]
    for key in expired:
        _TICKETS.pop(key, None)


def issue_log_ticket(thread_id: str, report_id: str, user_id: str = "") -> str:
    now = time.monotonic()
    owner = str(user_id or "")
    with _LOCK:
        _prune_locked(now)
        if len(_TICKETS) >= MAX_OPEN_TICKETS:
            raise LogTicketError("凭证过多，请稍后再试")
        if owner and sum(1 for row in _TICKETS.values() if row[3] == owner) >= MAX_TICKETS_PER_USER:
            raise LogTicketError("凭证过多，请稍后再试")
        ticket = secrets.token_urlsafe(24)
        _TICKETS[ticket] = (thread_id, report_id, now + TICKET_TTL_S, owner)
    return ticket


def consume_log_ticket(ticket: str, thread_id: str, report_id: str) -> None:
    with _LOCK:
        row = _TICKETS.pop(ticket, None)
    if row is None:
        raise LogTicketError("凭证无效")
    bound_thread, bound_report, expires_at, _owner = row
    if time.monotonic() > expires_at or bound_thread != thread_id or bound_report != report_id:
        raise LogTicketError("凭证无效")
