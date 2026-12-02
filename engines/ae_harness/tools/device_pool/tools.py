from __future__ import annotations

import json
import re

from typing import Any, Protocol

from agentscope.permission import PermissionBehavior, PermissionDecision
from agentscope.tool import FunctionTool

__all__ = [
    "DevicePort",
    "build_device_pool_readonly_tools",
    "build_device_pool_tools",
]

_ALLOW = PermissionDecision(behavior=PermissionBehavior.ALLOW, message="设备管理工具，允许执行")

_IPV4 = re.compile(r"^((25[0-5]|2[0-4]\d|[01]?\d?\d)\.){3}(25[0-5]|2[0-4]\d|[01]?\d?\d)$")

_STATUS = {
    "": "",
    "all": "",
    "全部": "",
    "online": "ONLINE",
    "在线": "ONLINE",
    "busy": "BUSY",
    "使用中": "BUSY",
}


class DevicePort(Protocol):
    async def _list_devices(self) -> dict: ...

    async def _connect_lan(self, addr: str, pair_port: str, pair_code: str) -> dict: ...

    async def _disconnect_lan(self, serial: str) -> None: ...

    async def _activate(self, serial: str) -> str: ...


def _ok(**payload: Any) -> str:
    return json.dumps({"status": True, **payload}, ensure_ascii=False)


def _fail(reason: str) -> str:
    return json.dumps({"status": False, "reason": reason}, ensure_ascii=False)


def _resolve_status(raw: str) -> str | None:
    key = str(raw or "").strip()
    if not key:
        return ""
    if key in _STATUS:
        return _STATUS[key]
    return _STATUS.get(key.lower())


def _port_ok(raw: str) -> bool:
    return raw.isdigit() and 1024 <= int(raw) <= 65535


def _split_address(address: str) -> tuple[str, str] | None:
    host, sep, port = str(address or "").strip().rpartition(":")
    if not sep or not _IPV4.match(host) or not _port_ok(port):
        return None
    return host, port


def _match(item: dict, keyword: str) -> bool:
    hay = " ".join(
        str(item.get(key) or "") for key in ("name", "model", "serial", "connection_addr")
    ).lower()
    return keyword.lower() in hay


async def _list_devices(port: DevicePort | None, keyword: str, status: str) -> str:
    if port is None:
        return _fail("设备能力未接入：当前会话没有设备操作工具")
    normalized = _resolve_status(status)
    if normalized is None:
        return _fail(f"未知状态：{status}；可选 online / busy / all")
    try:
        payload = await port._list_devices()
    except Exception as exc:  # noqa: BLE001 - 工具失败要转成可读结果
        return _fail(str(exc))
    items = list((payload or {}).get("devices") or [])
    keyword = str(keyword or "").strip()
    if normalized:
        items = [item for item in items if str(item.get("status") or "") == normalized]
    if keyword:
        items = [item for item in items if _match(item, keyword)]
    return _ok(count=len(items), devices=items)


async def _connect_lan_device(
    port: DevicePort | None, address: str, pair_port: str, pair_code: str
) -> str:
    if port is None:
        return _fail("设备能力未接入：当前会话没有设备操作工具")
    parsed = _split_address(address)
    if parsed is None:
        return _fail("地址不合法：需要 IPv4:端口，端口在 1024-65535 之间")
    host, port_text = parsed
    pair_port = str(pair_port or "").strip()
    pair_code = str(pair_code or "").strip()
    if bool(pair_port) != bool(pair_code):
        return _fail("配对端口与配对码必须同时提供")
    if pair_port and not _port_ok(pair_port):
        return _fail("配对端口不合法：端口在 1024-65535 之间")
    try:
        payload = await port._connect_lan(f"{host}:{port_text}", pair_port, pair_code)
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc))
    devices = list((payload or {}).get("devices") or [])
    return _ok(
        device=devices[0] if devices else {}, newly_added=(payload or {}).get("newly_added", 0)
    )


async def _disconnect_lan_device(port: DevicePort | None, serial: str) -> str:
    if port is None:
        return _fail("设备能力未接入：当前会话没有设备操作工具")
    clean = str(serial or "").strip()
    if not clean:
        return _fail("缺少设备 serial")
    try:
        await port._disconnect_lan(clean)
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc))
    return _ok(serial=clean, disconnected=True)


async def _activate_device(port: DevicePort | None, serial: str) -> str:
    if port is None:
        return _fail("设备能力未接入：当前会话没有设备操作工具")
    clean = str(serial or "").strip()
    if not clean:
        return _fail("缺少设备 serial")
    try:
        current = await port._activate(clean)
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc))
    return _ok(current=str(current or clean))


def build_device_pool_tools(*, port: DevicePort | None = None) -> list[FunctionTool]:
    async def list_devices(keyword: str = "", status: str = "") -> str:
        """查看与搜索平台设备。

        Args:
            keyword: 按名称、型号、序列号或可连地址模糊匹配，不区分大小写。
            status: online、busy 或 all；空值等同 all。
        """
        return await _list_devices(port, keyword, status)

    async def connect_lan_device(address: str, pair_port: str = "", pair_code: str = "") -> str:
        """通过局域网连接一台设备并登记到设备池。

        Args:
            address: 设备地址，格式为 IPv4:端口，例如 192.168.1.5:5555。
            pair_port: 首次配对的配对端口，必须与 pair_code 同时提供。
            pair_code: 首次配对的配对码，必须与 pair_port 同时提供。
        """
        return await _connect_lan_device(port, address, pair_port, pair_code)

    async def disconnect_lan_device(serial: str) -> str:
        """断开局域网连接的设备。

        Args:
            serial: 设备 serial，来自查看或连接结果。
        """
        return await _disconnect_lan_device(port, serial)

    async def activate_device(serial: str) -> str:
        """把一台在线设备设为当前设备。

        Args:
            serial: 设备 serial，来自查看结果。
        """
        return await _activate_device(port, serial)

    return [
        FunctionTool(list_devices, is_read_only=True, permission=_ALLOW),
        FunctionTool(connect_lan_device, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(disconnect_lan_device, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(activate_device, is_concurrency_safe=False, permission=_ALLOW),
    ]


def build_device_pool_readonly_tools(*, port: DevicePort | None = None) -> list[FunctionTool]:
    return build_device_pool_tools(port=port)[:1]
