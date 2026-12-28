"""
模块功能: ➡️ 用例库工具域：用例项目与用例的增删改查，数据操作由调用方注入端口 🏁
Python 调试: ➡️ python -m engines.ae_harness.tools.case_library 🏁
简介说明: ➡️
1. CaseLibraryPort: 调用方注入的用例库端口，绑定当前会话用户。
2. build_case_library_tools: 全部用例库工具（读 + 写）。
3. build_case_library_readonly_tools: 只读子集（列项目、列用例、看详情）。
🏁
"""

from __future__ import annotations

import json

from typing import Any, Protocol

from agentscope.permission import PermissionBehavior, PermissionDecision
from agentscope.tool import FunctionTool

__all__ = [
    "CaseLibraryPort",
    "build_case_library_readonly_tools",
    "build_case_library_tools",
]

_ALLOW = PermissionDecision(behavior=PermissionBehavior.ALLOW, message="用例库工具，允许执行")
_NO_PORT = "用例库能力未接入：当前会话没有用例库操作工具"
_PRIORITIES = ("P0", "P1", "P2")
_PAGE_LIMIT = 100
_READONLY_TOOLS = ("list_case_projects", "list_cases", "get_case")


class CaseLibraryPort(Protocol):
    """用例库端口。由平台侧实现并绑定当前用户，工具本身不接触 user_id。"""

    async def _list_projects(self) -> list[dict]: ...

    async def _get_sheet(self, project_id: int) -> dict: ...

    async def _create_project(self, name: str, description: str, library_kind: str) -> dict: ...

    async def _update_project(
        self, project_id: int, name: str | None, description: str | None
    ) -> dict: ...

    async def _delete_project(self, project_id: int) -> None: ...

    async def _create_row(self, project_id: int, fields: dict[str, Any]) -> dict: ...

    async def _update_row(self, project_id: int, case_id: str, fields: dict[str, Any]) -> dict: ...

    async def _delete_row(self, project_id: int, case_id: str) -> None: ...


def _ok(**payload: Any) -> str:
    return json.dumps({"status": True, **payload}, ensure_ascii=False)


def _fail(reason: str) -> str:
    return json.dumps({"status": False, "reason": reason}, ensure_ascii=False)


def _reason(exc: Exception) -> str:
    return str(exc).strip() or exc.__class__.__name__


def _row_matches(row: dict, needle: str) -> bool:
    haystack = " ".join(str(row.get(key) or "") for key in ("title", "module", "precondition"))
    for step in row.get("steps") or []:
        if isinstance(step, dict):
            haystack += " " + str(step.get("action") or "") + " " + str(step.get("assertion") or "")
    return needle in haystack.lower()


def _summary(row: dict) -> dict:
    steps = row.get("steps") or []
    return {
        "id": row.get("id", ""),
        "title": row.get("title", ""),
        "priority": row.get("priority", ""),
        "system": row.get("system", ""),
        "business_type": row.get("business_type", ""),
        "module": row.get("module", ""),
        "step_count": row.get("step_count", len(steps)),
        "updated_at": row.get("updated_at", ""),
    }


async def _list_case_projects(port: CaseLibraryPort | None) -> str:
    if port is None:
        return _fail(_NO_PORT)
    try:
        projects = await port._list_projects()
    except Exception as exc:  # noqa: BLE001 - 工具失败要转成可读结果
        return _fail(_reason(exc))
    items = list(projects or [])
    return _ok(count=len(items), projects=items)


async def _list_cases(
    port: CaseLibraryPort | None,
    project_id: int,
    keyword: str,
    module: str,
    priority: str,
    limit: int,
    offset: int,
) -> str:
    if port is None:
        return _fail(_NO_PORT)
    priority = str(priority or "").strip().upper()
    if priority and priority not in _PRIORITIES:
        return _fail("优先级无效，可选：P0 / P1 / P2")
    try:
        limit = int(limit)
        offset = int(offset)
    except (TypeError, ValueError):
        return _fail("limit 与 offset 必须是整数")
    if not 1 <= limit <= _PAGE_LIMIT:
        return _fail(f"limit 必须在 1 到 {_PAGE_LIMIT} 之间")
    if offset < 0:
        return _fail("offset 不能小于 0")
    try:
        sheet = await port._get_sheet(int(project_id))
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    rows = list((sheet or {}).get("rows") or [])
    needle = str(keyword or "").strip().lower()
    module_name = str(module or "").strip()
    matched = []
    for row in rows:
        if priority and row.get("priority") != priority:
            continue
        if module_name and str(row.get("module") or "") != module_name:
            continue
        if needle and not _row_matches(row, needle):
            continue
        matched.append(row)
    page = matched[offset : offset + limit]
    summaries = [_summary(row) for row in page]
    return _ok(
        project=(sheet or {}).get("project") or {},
        matched=len(matched),
        offset=offset,
        limit=limit,
        returned=len(summaries),
        has_more=offset + len(summaries) < len(matched),
        rows=summaries,
    )


async def _get_case(port: CaseLibraryPort | None, project_id: int, case_id: str) -> str:
    if port is None:
        return _fail(_NO_PORT)
    clean = str(case_id or "").strip()
    if not clean:
        return _fail("缺少用例编号 case_id")
    try:
        sheet = await port._get_sheet(int(project_id))
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    for row in (sheet or {}).get("rows") or []:
        if str(row.get("id")) == clean:
            return _ok(case=row)
    return _fail("用例不存在")


async def _create_case_project(
    port: CaseLibraryPort | None, name: str, description: str, library_kind: str
) -> str:
    if port is None:
        return _fail(_NO_PORT)
    try:
        project = await port._create_project(
            name=str(name or "").strip(),
            description=str(description or "").strip(),
            library_kind=str(library_kind or "").strip(),
        )
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    return _ok(project=project)


async def _update_case_project(
    port: CaseLibraryPort | None,
    project_id: int,
    name: str | None,
    description: str | None,
) -> str:
    if port is None:
        return _fail(_NO_PORT)
    if name is None and description is None:
        return _fail("没有需要修改的字段")
    try:
        project = await port._update_project(int(project_id), name, description)
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    return _ok(project=project)


async def _delete_case_project(port: CaseLibraryPort | None, project_id: int) -> str:
    if port is None:
        return _fail(_NO_PORT)
    try:
        await port._delete_project(int(project_id))
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    return _ok(project_id=int(project_id), deleted=True)


async def _create_case(
    port: CaseLibraryPort | None,
    project_id: int,
    title: str,
    priority: str,
    system: str,
    business_type: str,
    module: str,
    precondition: str,
    steps: list[dict],
) -> str:
    if port is None:
        return _fail(_NO_PORT)
    fields = {
        "title": title,
        "priority": priority,
        "system": system,
        "business_type": business_type,
        "module": module,
        "precondition": precondition,
        "steps": steps,
    }
    try:
        row = await port._create_row(int(project_id), fields)
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    return _ok(case=row)


async def _update_case(
    port: CaseLibraryPort | None,
    project_id: int,
    case_id: str,
    title: str | None,
    priority: str | None,
    system: str | None,
    business_type: str | None,
    module: str | None,
    precondition: str | None,
    steps: list[dict] | None,
) -> str:
    if port is None:
        return _fail(_NO_PORT)
    field_names = ("title", "priority", "system", "business_type", "module", "precondition")
    values = (title, priority, system, business_type, module, precondition)
    fields = {key: value for key, value in zip(field_names, values) if value is not None}
    if steps is not None:
        fields["steps"] = steps
    if not fields:
        return _fail("没有需要修改的字段")
    try:
        row = await port._update_row(int(project_id), str(case_id or "").strip(), fields)
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    return _ok(case=row)


async def _delete_case(port: CaseLibraryPort | None, project_id: int, case_id: str) -> str:
    if port is None:
        return _fail(_NO_PORT)
    clean = str(case_id or "").strip()
    if not clean:
        return _fail("缺少用例编号 case_id")
    try:
        await port._delete_row(int(project_id), clean)
    except Exception as exc:  # noqa: BLE001
        return _fail(_reason(exc))
    return _ok(project_id=int(project_id), case_id=clean, deleted=True)


def build_case_library_tools(*, port: CaseLibraryPort | None = None) -> list[FunctionTool]:
    """用例库工具：项目与用例的增删改查。"""

    async def list_case_projects() -> str:
        """列出当前用户自己的用例项目。

        返回每个项目的 id、名称、描述、库类型（automation 自动化 / functional 功能）、
        用例数与上限（一个项目最多 999 条）。
        """
        return await _list_case_projects(port)

    async def list_cases(
        project_id: int,
        keyword: str = "",
        module: str = "",
        priority: str = "",
        limit: int = 20,
        offset: int = 0,
    ) -> str:
        """分页查看一个项目里的用例摘要，不返回完整步骤。

        Args:
            project_id: 用例项目编号，来自 list_case_projects。
            keyword: 按标题、模块、前置条件或步骤文本模糊搜索，不区分大小写。
            module: 按模块名精确筛选。
            priority: 按优先级筛选，可选 P0 / P1 / P2。
            limit: 每页条数，1 到 100，默认 20。
            offset: 跳过前多少条，默认 0。
        """
        return await _list_cases(port, project_id, keyword, module, priority, limit, offset)

    async def get_case(project_id: int, case_id: str) -> str:
        """读取一条用例的完整内容，包括前置条件和全部步骤。

        Args:
            project_id: 用例项目编号。
            case_id: 用例编号，来自 list_cases 的返回。
        """
        return await _get_case(port, project_id, case_id)

    async def create_case_project(name: str, library_kind: str, description: str = "") -> str:
        """在当前用户名下新建一个用例项目。

        Args:
            name: 项目名称，同一用户名下不能重名。
            library_kind: 库类型，只能取 automation（自动化）或 functional（功能），创建后不可修改。
            description: 项目描述，可省略。
        """
        return await _create_case_project(port, name, description, library_kind)

    async def update_case_project(
        project_id: int, name: str | None = None, description: str | None = None
    ) -> str:
        """修改用例项目的名称或描述，库类型不可修改。

        Args:
            project_id: 用例项目编号。
            name: 新项目名称；不传则不改。
            description: 新项目描述；不传则不改。
        """
        return await _update_case_project(port, project_id, name, description)

    async def delete_case_project(project_id: int) -> str:
        """删除一个用例项目及其全部用例，不可恢复。

        Args:
            project_id: 用例项目编号。
        """
        return await _delete_case_project(port, project_id)

    async def create_case(
        project_id: int,
        title: str,
        steps: list[dict],
        priority: str = "P1",
        system: str = "ANDROID",
        business_type: str = "appliance",
        module: str = "",
        precondition: str = "",
    ) -> str:
        """在一个项目里新增一条用例。

        Args:
            project_id: 用例项目编号。
            title: 用例标题。
            steps: 步骤数组，至少一步；每步包含 action（动作）与 assertion（断言），都不能为空。
            priority: 优先级：P0 / P1 / P2，默认 P1。
            system: 系统：ANDROID / WEB / IOS / API，默认 ANDROID。
            business_type: 业务类型：appliance（家电）/ lighting（照明）/ app（APP），默认 appliance。
            module: 所属功能模块，可省略。
            precondition: 前置条件，可省略。
        """
        return await _create_case(
            port,
            project_id,
            title,
            priority,
            system,
            business_type,
            module,
            precondition,
            steps,
        )

    async def update_case(
        project_id: int,
        case_id: str,
        title: str | None = None,
        priority: str | None = None,
        system: str | None = None,
        business_type: str | None = None,
        module: str | None = None,
        precondition: str | None = None,
        steps: list[dict] | None = None,
    ) -> str:
        """修改一条用例，只传要改的字段。

        注意：传入 steps 会整组替换原有步骤，必须传完整步骤列表。

        Args:
            project_id: 用例项目编号。
            case_id: 用例编号。
            title: 新标题。
            priority: 新优先级：P0 / P1 / P2。
            system: 新系统：ANDROID / WEB / IOS / API。
            business_type: 新业务类型：appliance / lighting / app。
            module: 新功能模块。
            precondition: 新前置条件。
            steps: 完整的新步骤数组，每步包含 action 与 assertion；不传则不改步骤。
        """
        return await _update_case(
            port,
            project_id,
            case_id,
            title,
            priority,
            system,
            business_type,
            module,
            precondition,
            steps,
        )

    async def delete_case(project_id: int, case_id: str) -> str:
        """删除一条用例，不可恢复。

        Args:
            project_id: 用例项目编号。
            case_id: 用例编号。
        """
        return await _delete_case(port, project_id, case_id)

    return [
        FunctionTool(list_case_projects, is_read_only=True, permission=_ALLOW),
        FunctionTool(list_cases, is_read_only=True, permission=_ALLOW),
        FunctionTool(get_case, is_read_only=True, permission=_ALLOW),
        FunctionTool(create_case_project, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(update_case_project, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(delete_case_project, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(create_case, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(update_case, is_concurrency_safe=False, permission=_ALLOW),
        FunctionTool(delete_case, is_concurrency_safe=False, permission=_ALLOW),
    ]


def build_case_library_readonly_tools(*, port: CaseLibraryPort | None = None) -> list[FunctionTool]:
    tools = build_case_library_tools(port=port)
    return [tool for tool in tools if tool.name in _READONLY_TOOLS]
