from __future__ import annotations

import asyncio
import base64
import hashlib
import logging
import os
import threading

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.db import close_old_connections, connections

_PREFIX = "v1:"
_DOMAIN = b"model-config-api-key-v1:"
logger = logging.getLogger(__name__)


def _fernet_for(secret: str) -> Fernet:
    digest = hashlib.sha256(_DOMAIN + str(secret).encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def _fernet() -> Fernet:
    return _fernet_for(settings.SECRET_KEY)


def _fernet_keys() -> list[Fernet]:
    values = [settings.SECRET_KEY]
    fallbacks = getattr(settings, "SECRET_KEY_FALLBACKS", None) or []
    for value in fallbacks:
        if value and value not in values:
            values.append(value)
    return [_fernet_for(value) for value in values]


def encrypt_api_key(value: str) -> str:
    return _PREFIX + _fernet().encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_api_key(token: str) -> str:
    text = str(token or "")
    if not text.startswith(_PREFIX):
        return ""
    try:
        encrypted = text[len(_PREFIX) :].encode("ascii")
    except UnicodeEncodeError:
        logger.warning("model-config API key decryption failed")
        return ""
    for fernet in _fernet_keys():
        try:
            return fernet.decrypt(encrypted).decode("utf-8")
        except (InvalidToken, ValueError):
            continue
    logger.warning("model-config API key decryption failed")
    return ""


def api_key_hint(value: str) -> str:
    text = str(value or "").strip()
    return text[-4:] if len(text) >= 8 else ""


def resolve_secret(label: str) -> str:
    text = str(label or "")
    if "#" not in text:
        return ""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return _resolve_secret_record(text)
    return _resolve_secret_in_worker(text)


def _resolve_secret_record(text: str) -> str:
    from backend.apps.model_config.models import AIModelCredential

    if text.startswith("AICREDENTIAL#"):
        try:
            credential_id = int(text.split("#", 1)[1])
        except (TypeError, ValueError):
            return ""
        credential = (
            AIModelCredential.objects.filter(pk=credential_id)
            .exclude(api_key_encrypted="")
            .only("api_key_encrypted")
            .first()
        )
        return decrypt_api_key(credential.api_key_encrypted) if credential is not None else ""
    return ""


def _resolve_secret_in_worker(text: str) -> str:
    result: dict[str, object] = {}

    def run() -> None:
        close_old_connections()
        try:
            result["value"] = _resolve_secret_record(text)
        except Exception as exc:  # noqa: BLE001 - 把工作线程异常回传给调用方
            result["error"] = exc
        finally:
            connections.close_all()

    worker = threading.Thread(
        target=run,
        name="model-config-secret-resolver",
        daemon=True,
    )
    worker.start()
    worker.join()
    error = result.get("error")
    if isinstance(error, Exception):
        raise error
    return str(result.get("value") or "")


def resolve_configured_api_key(label: str) -> str:
    text = str(label or "")
    stored = resolve_secret(text)
    if stored:
        return stored
    return str(os.environ.get(text, "") or "")
