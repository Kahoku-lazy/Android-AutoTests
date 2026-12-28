from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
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

_Builder = Callable[[Any], list]

_DOMAINS: dict[str, dict[str, _Builder]] = {
    "adb": {
        "all": lambda port: build_adb_tools(),
        "readonly": lambda port: build_adb_readonly_tools(),
    },
    "case_library": {
        "all": lambda port: build_case_library_tools(port=port),
        "readonly": lambda port: build_case_library_readonly_tools(port=port),
    },
    "document": {
        "all": lambda port: build_document_tools(),
        "readonly": lambda port: build_document_readonly_tools(),
    },
    "device_pool": {
        "all": lambda port: build_device_pool_tools(port=port),
        "readonly": lambda port: build_device_pool_readonly_tools(port=port),
    },
    "serial_log": {
        "all": lambda port: build_serial_log_tools(),
        "readonly": lambda port: build_serial_log_tools(),
    },
}


def domain_presets() -> dict[str, set[str]]:
    return {domain: set(presets) for domain, presets in _DOMAINS.items()}


def build_skill_tools(skills: Sequence[Any], ports: Mapping[str, Any] | None = None) -> list:
    """按技能声明的工具域挂载工具；ports 按工具域名提供各自的端口。"""
    port_map = dict(ports or {})
    seen: set[str] = set()
    mounted: list = []
    for skill in skills:
        for item in getattr(skill, "tools", ()) or ():
            domain = str(item.get("domain") or "")
            builder = _DOMAINS.get(domain, {}).get(str(item.get("preset") or "all"))
            if builder is None:
                continue
            for tool in builder(port_map.get(domain)):
                if tool.name in seen:
                    continue
                seen.add(tool.name)
                mounted.append(tool)
    return mounted
