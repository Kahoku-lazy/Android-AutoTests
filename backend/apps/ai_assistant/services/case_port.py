from __future__ import annotations

from typing import Any

from asgiref.sync import sync_to_async

from backend.apps.case_manager.api import (
    create_project,
    create_row,
    delete_project,
    delete_row,
    get_sheet,
    list_projects,
    update_project,
    update_row,
)

__all__ = ["CasePort"]


class CasePort:
    """用例库工具端口：把当前会话用户绑定到用例库 API，工具不接触 user_id。

    只按 created_by 操作当前用户自己的项目（include_all 保持默认 False），
    每次调用经 sync_to_async 回到同步 ORM 上下文。
    """

    def __init__(self, user_id: str) -> None:
        self.user_id = str(user_id or "")

    async def _run(self, func, *args, **kwargs):
        return await sync_to_async(func, thread_sensitive=True)(*args, **kwargs)

    async def _list_projects(self) -> list[dict[str, Any]]:
        return await self._run(list_projects, user_id=self.user_id)

    async def _get_sheet(self, project_id: int) -> dict[str, Any]:
        return await self._run(get_sheet, project_id=project_id, user_id=self.user_id)

    async def _create_project(self, name: str, description: str, library_kind: str) -> dict:
        return await self._run(
            create_project,
            name=name,
            description=description,
            library_kind=library_kind,
            user_id=self.user_id,
        )

    async def _update_project(
        self, project_id: int, name: str | None, description: str | None
    ) -> dict:
        return await self._run(
            update_project,
            project_id=project_id,
            user_id=self.user_id,
            name=name,
            description=description,
        )

    async def _delete_project(self, project_id: int) -> None:
        await self._run(delete_project, project_id=project_id, user_id=self.user_id)

    async def _create_row(self, project_id: int, fields: dict[str, Any]) -> dict:
        return await self._run(create_row, project_id=project_id, user_id=self.user_id, **fields)

    async def _update_row(self, project_id: int, case_id: str, fields: dict[str, Any]) -> dict:
        return await self._run(
            update_row,
            project_id=project_id,
            case_id=case_id,
            user_id=self.user_id,
            **fields,
        )

    async def _delete_row(self, project_id: int, case_id: str) -> None:
        await self._run(delete_row, project_id=project_id, case_id=case_id, user_id=self.user_id)
