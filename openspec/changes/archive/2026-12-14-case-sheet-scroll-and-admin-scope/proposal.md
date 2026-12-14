## Why

用例项目表在数据一多就不可用：表纸被 `flex` 压到剩余高度后又被 `overflow: hidden` 裁掉，纵向滚不动、横向滚动条被挤出可视区，最后一列永远看不到。同时超级管理员看不到别人创建的用例项目（例如「家电设备-2C」），因为 `list_projects()` 写死按 `created_by` 过滤——数据在库里，权限上却看不见。

## What Changes

- 用例项目表改成**表内滚动 + 表头吸顶**：表体在表纸内纵向滚动，表头不随内容滚走；表纸高度取「可用空间」，横向滚动条常驻在表纸底部、不再被裁。
- 项目列表卡片显示**创建者**，超管能分清项目归属。
- 新增**超管数据范围**：`is_superuser` 账号可列出、打开、编辑、删除、导入、保存**全部用户**的用例项目与用例；非超管行为不变（仍只看到自己的项目）。
- 不改：用途例表的列定义、分组/筛选/视图保存逻辑、非超管的数据隔离。

## 关联文档

无 PRD 需求编号：来自需求方对 `/cases/projects/20`（H6810-01）溢出截图与「超管看不到家电设备-2C」的反馈。
原型与实测：`temps/probe_overflow.mjs`（溢出量化）、`temps/case-sheet-typography-proto.html`（同页视觉基线）。

## Capabilities

### New Capabilities

- `case-project-admin-scope`: 超级管理员对用例项目的可见范围与写权限（跨 `created_by` 读写全部项目），以及普通账号仍只见自己项目的边界。

### Modified Capabilities

- `case-project-sheet`: 新增「数据区可达」要求（表内纵向滚动、表头吸顶、横向滚动条常驻）与「项目列表显示创建者」要求。

## Impact

- 后端：`backend/apps/case_manager/api_projects.py`（`list_projects` / `get_project` / `serialize_project`）、`api_rows.py`（`create_row` / `update_row` / `delete_row` / `save_sheet_view` / `import_yaml_text` 的项目查找）、`views_drf.py`（统一按 `is_superuser` 传入范围）；复用 `backend/shared/users.py` 的 `is_superuser` 与 `usernames_by_id`。
- 前端：`modules/case-manager/ProjectList.vue`（卡片创建者）、`components/SheetTable.vue`（表高交给表纸）、`ProjectSheet.style.css`（表纸 flex 尺寸与吸顶）、`types.ts`（`created_by_name`）。
- 测试：`tests/case/integration/` 新增超管可见性用例；前端用 Playwright 量 `scrollWidth/scrollHeight` 与表头位置。
- 无数据迁移、无路由、无接口路径变化；列表响应新增一个字段（向后兼容）。
