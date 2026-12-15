from __future__ import annotations

import json

from typing import Protocol

from agentscope.permission import PermissionBehavior, PermissionDecision
from agentscope.tool import FunctionTool

__all__ = ["SerialLogPort", "build_serial_log_tools"]

_ALLOW = PermissionDecision(behavior=PermissionBehavior.ALLOW, message="串口日志只读工具，允许执行")


class SerialLogPort(Protocol):
    async def _list_logs(self) -> dict: ...

    async def _search_logs(self, params: dict) -> dict: ...


def _fail(reason: str) -> str:
    return json.dumps(
        {"status": False, "conclusion": "unavailable", "note": reason}, ensure_ascii=False
    )


def _dump(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)


async def _list_logs(port: SerialLogPort | None) -> str:
    if port is None:
        return _fail("串口日志能力未接入：当前会话没有该工具")
    try:
        return _dump(await port._list_logs())
    except Exception as exc:  # noqa: BLE001 - 工具失败要转成可读结果
        return _fail(str(exc))


async def _search_logs(port: SerialLogPort | None, params: dict) -> str:
    if port is None:
        return _fail("串口日志能力未接入：当前会话没有该工具")
    try:
        return _dump(await port._search_logs(params))
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc))


def build_serial_log_tools(*, port: SerialLogPort | None = None) -> list[FunctionTool]:
    capability = port

    async def list_serial_logs() -> str:
        """列出平台已登记的串口日志端口、SKU 与可查询的时间覆盖范围。"""
        return await _list_logs(capability)

    async def search_serial_log(
        sku: str = "",
        port: int = 0,
        pattern: str = "",
        start: str = "",
        end: str = "",
        mode: str = "lines",
        limit: int = 50,
        context: int = 0,
        exclude: str = "",
        ignore_case: bool = True,
        span_seconds: int = 0,
        max_scan_lines: int = 0,
    ) -> str:
        """按 SKU 或端口、时间区间与正则检索平台采集的串口日志。

        Args:
            sku: SKU 名称（不区分大小写），与 port 至少提供一个。
            port: 端口号，用于收窄同 SKU 多端口；0 表示不指定。
            pattern: Python 正则（re.search），空表示不过滤；宽区间 lines 模式必须提供。
            start: 开始时间，支持 YYYY-MM-DD HH:MM:SS[,mmm]、YYYY/MM/DD、HH:MM:SS（当天）、-30m / -2h / -3d 等。
            end: 结束时间，仅日期时包含当天整天；为空则取 start 加 span_seconds。
            mode: lines 返回命中原文，count 返回命中数与分桶，stats 返回模板聚类频次。
            limit: 返回命中条数上限，1~200，默认 50。
            context: 命中行前后各带的行数，0~3，默认 0。
            exclude: 噪声正则黑名单，命中的行不计入结果。
            ignore_case: 正则是否忽略大小写，默认 true。
            span_seconds: 未给 end 时的区间跨度秒数，默认 30，上限 3600；0 表示用默认值。
            max_scan_lines: 扫描行数硬上限，0 表示用默认值 200000。
        """
        return await _search_logs(
            capability,
            {
                "sku": sku,
                "port": port,
                "pattern": pattern,
                "start": start,
                "end": end,
                "mode": mode,
                "limit": limit,
                "context": context,
                "exclude": exclude,
                "ignore_case": ignore_case,
                "span_seconds": span_seconds,
                "max_scan_lines": max_scan_lines,
            },
        )

    return [
        FunctionTool(list_serial_logs, is_read_only=True, permission=_ALLOW),
        FunctionTool(search_serial_log, is_read_only=True, permission=_ALLOW),
    ]
