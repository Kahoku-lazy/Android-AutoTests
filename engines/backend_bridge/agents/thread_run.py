from __future__ import annotations

import hashlib
import json

from collections.abc import Mapping

from engines.ae_harness.middleware.control import CancelMiddleware, CancelToken
from engines.ae_harness.middleware.observer import ObservationMiddleware
from engines.backend_bridge.agents.card_agent import build_card_agent

__all__ = [
    "drop_thread",
    "request_thread_cancel",
    "thread_agent",
    "thread_cancel_token",
    "thread_observer",
]

_AGENTS: dict[str, object] = {}
_CANCELS: dict[str, CancelToken] = {}
_OBSERVERS: dict[str, ObservationMiddleware] = {}


def _agent_key(thread_id: str, snapshot: dict, assistant_id: str = "") -> str:
    fingerprint = hashlib.sha1(
        json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:10]
    return f"{thread_id}|{snapshot.get('user_id') or ''}|{assistant_id}|{fingerprint}"


async def thread_agent(
    thread_id: str,
    snapshot: dict,
    *,
    assistant_id: str = "",
    ports: Mapping[str, object] | None = None,
    is_admin: bool = False,
) -> object:
    key = thread_id.strip()
    if not key:
        raise ValueError("thread_id 不能为空")
    cache_key = _agent_key(key, snapshot, assistant_id)
    current = _AGENTS.get(cache_key)
    if current is not None:
        return current
    observer = _OBSERVERS.get(key) or ObservationMiddleware(capture_messages=True)
    _OBSERVERS[key] = observer
    bundle = await build_card_agent(
        name=str(snapshot.get("name") or "assistant"),
        provider=str(snapshot["provider"]),
        credential_type=str(snapshot.get("credential_type") or ""),
        api_key_env=str(snapshot["api_key_env"]),
        model_name=str(snapshot["model_name"]),
        base_url=str(snapshot.get("base_url") or ""),
        connection=dict(snapshot.get("connection") or {}),
        model_class=str(snapshot.get("model_class") or ""),
        formatter=str(snapshot.get("formatter") or ""),
        input_types=[str(item) for item in snapshot.get("input_types") or []],
        model_config_id=int(snapshot.get("model_config_id") or 0) or None,
        parameters=dict(snapshot.get("parameters") or {}),
        system_prompt=str(snapshot.get("system_prompt") or ""),
        tools=list(snapshot.get("tools") or []),
        skills=list(snapshot.get("skills") or []),
        is_admin=is_admin,
        ports=ports,
        observers=[CancelMiddleware(thread_cancel_token(key)), observer],
    )
    _AGENTS[cache_key] = bundle.agent
    return bundle.agent


def thread_observer(thread_id: str) -> ObservationMiddleware | None:
    return _OBSERVERS.get(thread_id.strip())


def thread_cancel_token(thread_id: str) -> CancelToken:
    key = thread_id.strip()
    token = _CANCELS.get(key)
    if token is None:
        token = CancelToken(reason="用户取消")
        _CANCELS[key] = token
    return token


def request_thread_cancel(thread_id: str) -> bool:
    token = _CANCELS.get(thread_id.strip())
    if token is None:
        return False
    token.cancel("用户取消")
    return True


def drop_thread(thread_id: str) -> None:
    key = thread_id.strip()
    for cache_key in [item for item in _AGENTS if item.startswith(f"{key}|")]:
        _AGENTS.pop(cache_key, None)
    _CANCELS.pop(key, None)
    _OBSERVERS.pop(key, None)
