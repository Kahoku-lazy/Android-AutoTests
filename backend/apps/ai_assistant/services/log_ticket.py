from __future__ import annotations

from django.core import signing

TICKET_TTL_S = 60
SALT = "assistant-log-ticket"


class LogTicketError(Exception):
    pass


def issue_log_ticket(thread_id: str, report_id: str) -> str:
    return signing.dumps(
        {"thread": thread_id, "report": report_id},
        salt=SALT,
        compress=True,
    )


def consume_log_ticket(ticket: str, thread_id: str, report_id: str) -> None:
    try:
        payload = signing.loads(ticket, salt=SALT, max_age=TICKET_TTL_S)
    except signing.BadSignature as exc:
        raise LogTicketError("凭证无效") from exc
    if payload.get("thread") != thread_id or payload.get("report") != report_id:
        raise LogTicketError("凭证无效")
