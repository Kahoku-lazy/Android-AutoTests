from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from engines.ae_harness.tools import build_adb_readonly_tools, build_adb_tools
from engines.ae_harness.tools.case_library.tools import (
    build_case_library_readonly_tools,
    build_case_library_tools,
)
from engines.ae_harness.tools.device_pool import (
    build_device_pool_readonly_tools,
    build_device_pool_tools,
)
from engines.ae_harness.tools.document.tools import (
    build_document_readonly_tools,
    build_document_tools,
)
from engines.ae_harness.tools.serial_log import build_serial_log_tools

__all__ = ["build_skill_tools", "domain_presets"]

_Builder = Callable[[Any, Any], list]

_DOMAINS: dict[str, dict[str, _Builder]] = {
    "adb": {
        "all": lambda port, log_port: build_adb_tools(),
        "readonly": lambda port, log_port: build_adb_readonly_tools(),
    },
    "case_library": {
        "all": lambda port, log_port: build_case_library_tools(),
        "readonly": lambda port, log_port: build_case_library_readonly_tools(),
    },
    "document": {
        "all": lambda port, log_port: build_document_tools(),
        "readonly": lambda port, log_port: build_document_readonly_tools(),
    },
    "device_pool": {
        "all": lambda port, log_port: build_device_pool_tools(port=port),
        "readonly": lambda port, log_port: build_device_pool_readonly_tools(port=port),
    },
    "serial_log": {
        "all": lambda port, log_port: build_serial_log_tools(port=log_port),
        "readonly": lambda port, log_port: build_serial_log_tools(port=log_port),
    },
}


def domain_presets() -> dict[str, set[str]]:
    return {domain: set(presets) for domain, presets in _DOMAINS.items()}


def build_skill_tools(skills: Sequence[Any], port: Any = None, log_port: Any = None) -> list:
    seen: set[str] = set()
    mounted: list = []
    for skill in skills:
        for item in getattr(skill, "tools", ()) or ():
            builder = _DOMAINS.get(str(item.get("domain") or ""), {}).get(
                str(item.get("preset") or "all")
            )
            if builder is None:
                continue
            for tool in builder(port, log_port):
                if tool.name in seen:
                    continue
                seen.add(tool.name)
                mounted.append(tool)
    return mounted
