## 1. 后端：超管数据范围（P0）

- [x] 1.1 `backend/apps/case_manager/api_projects.py`：`list_projects` 与 `get_project` 增加关键字参数 `include_all: bool = False`，为真时跳过 `created_by` 过滤；`serialize_project` 增加 `created_by_name`，`list_projects` 用 `usernames_by_id()` 批量解析避免 N+1。验证：`list_projects(user_id="1")` 行为不变；`include_all=True` 返回全部账号的项目（实测 11 个项目含 kahoku 创建的「家电设备-2C」）。
- [x] 1.2 `backend/apps/case_manager/api_rows.py`：`create_row` / `update_row` / `delete_row` / `import_yaml_text` 透传 `include_all` 到项目查找；`list_automation_projects` 同步支持。验证：超管对他人项目行写成功，普通账号 404。
- [x] 1.3 `backend/apps/case_manager/views_drf.py`：每个动作统一 `include_all=is_superuser(uid)`（`list` / `partial_update` / `destroy` / `add_row` / `edit_row` / `remove_row` / `import_yaml` / `automation`）。验证：`tests/case` 7 条全绿。
- [x] 1.4 新增集成测试 `tests/case/integration/test_case_project_admin_scope.py`：超管列表含他人项目且带创建者名；普通账号列表不含；超管对他人项目建行、改行、删行成功且项目归属不变；普通账号越权 404 且无落库。验证：3 条全绿。

## 2. 前端：表内滚动 + 表头吸顶（P0）

- [x] 2.1 `frontend/src/modules/case-manager/components/SheetTable.vue`：给 `AppTable` 传 `height="100%"`，由 Element Plus 接管固定表头与表体滚动。验证：12 行项目表体 `scrollHeight 734 > clientHeight 531`，纵向滚动生效，滚动后表头仍在容器内。
- [x] 2.2 `frontend/src/modules/case-manager/ProjectSheet.style.css`：`.case-sheet-page :deep(.ac-table-wrap)` 设 `flex: 1 1 auto; min-height: var(--px-240)`。验证：表纸高度取剩余空间，`clipped` 由 true 变 false（表体不再超出表纸）。
- [x] 2.3 横向可达：表纸内横向滚动条在视口内（top 0 < 885），可拖到最右（scrollLeft 198），「更新时间」列完整落在表纸内（右边界 1561 ≤ 表纸 1562），页面本身无横向滚动（1586 == 1586）。

## 3. 前端：项目列表创建者（P1）

- [x] 3.1 `frontend/src/modules/case-manager/types.ts`：`CaseProject` 增加 `created_by_name: string`。
- [x] 3.2 `frontend/src/modules/case-manager/ProjectList.vue`：卡片 meta 追加「创建者 xxx」。验证：`家电设备-2C` 卡片显示「创建者 kahoku」，当前登录账号为 admin。

## 4. 门禁与实测

- [x] 4.1 `python manage.py check` 通过；`ruff check` + `ruff format --check backend/apps/case_manager` 全绿。
- [x] 4.2 `cd frontend && npm run lint:styles` 全批通过；`npm run typecheck` 无错；`npm run build` 28.25s 通过。
- [x] 4.3 `cd frontend && npm test` 718/718 通过（无回归）。
- [x] 4.4 浏览器实测：超管在 `/cases` 看到 11 个项目（含 kahoku 的「家电设备-2C」「测试模块」「H705F」「H6810-01」）且都显示创建者；打开 kahoku 的 `/cases/projects/21` 表体可纵向滚、表头吸顶、横向可拖到最右；页面无横向滚动。
- [x] 4.5 `openspec validate case-sheet-scroll-and-admin-scope --strict` 通过。
- [x] 4.6 存量失败已排除：`tests/arch/unit/test_api_path_callers.py`（2 条）与 `test_view_write_convergence.py::views.py5` 在改动前基线同样失败，与本次无关。

## 5. 收口

- [x] 5.1 文档：`.agents/docs/` 无「用例项目按创建者隔离」的描述，无需改；口径变化只落在 `openspec/specs/`。
- [ ] 5.2 归档：`openspec archive case-sheet-scroll-and-admin-scope`（等需求方看过实际页面）。
- [x] 5.3 存量授权洞同步收紧：`_visible_project` 增加 `include_all`，`get_sheet` / `save_sheet_view` 透传；View 层统一 `include_all=_include_all(request)`。验证：普通账号读他人项目 `LookupError`（集成测试 `test_project_sheet_reads_are_scoped_to_owner`），超管读他人项目 12 行正常。

