from __future__ import annotations

import os

from collections.abc import Callable, Mapping
from functools import lru_cache
from pathlib import Path

from dotenv import dotenv_values

__all__ = ["load_secret", "set_secret_resolver"]

_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
_SECRET_RESOLVER: Callable[[str], str] | None = None


def set_secret_resolver(resolver: Callable[[str], str] | None) -> None:
    global _SECRET_RESOLVER
    _SECRET_RESOLVER = resolver


@lru_cache(maxsize=1)
def _dotenv() -> dict[str, str]:
    if not _ENV_PATH.exists():
        return {}
    return {str(key): str(value) for key, value in dotenv_values(_ENV_PATH).items() if value}


def load_secret(name: str, environ: Mapping[str, str] | None = None) -> str:
    if environ is not None:
        return str(environ.get(name) or "")
    value = str(_dotenv().get(name) or os.environ.get(name, ""))
    if value:
        return value
    if _SECRET_RESOLVER is not None and "#" in name:
        return str(_SECRET_RESOLVER(name) or "")
    return ""
