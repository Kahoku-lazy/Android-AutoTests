from __future__ import annotations

import os

from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path

from dotenv import dotenv_values

__all__ = ["load_secret"]

_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"


@lru_cache(maxsize=1)
def _dotenv() -> dict[str, str]:
    if not _ENV_PATH.exists():
        return {}
    return {str(key): str(value) for key, value in dotenv_values(_ENV_PATH).items() if value}


def load_secret(name: str, environ: Mapping[str, str] | None = None) -> str:
    if environ is not None:
        return str(environ.get(name) or "")
    return str(_dotenv().get(name) or os.environ.get(name, ""))
