## Why

报告产物目前没有任何删除入口：单次运行目录约 50MB（`aligned.json` 28MB + `.jsonl` 15MB + `raw.jsonl` 10MB + 媒体目录），只能靠手工删磁盘或逐个删任务；而台账行是从 `Task.result` 与 `AIAssistantMessage.report_id` 派生的，只删文件会留下点开即 404 的幽灵行。同时「测试报告」与「任务清单」两张表都没有勾选多行的批量删除。

## What Changes

- 新增报告删除接口 `POST /api/reports/delete/`（按行定位批量）与 `POST /api/reports/clear/`（全库）；每条行为 = 删该次运行的产物目录 + 解除任务 / 消息上的报告定位，逐条尽力并回报成功与失败条数。
- 新增任务批量删除接口 `POST /api/tasks/delete/`（`ids` 列表），逐条复用现有单条删除语义（媒体清理、排队任务释放设备）。
- 报告台账新增勾选列、`删除所选（N）` 与 `调试 · 清空`（与任务清单同款二次确认）。
- 任务清单新增勾选列与 `删除所选（N）`；既有 `调试 · 清空` 行为不变。
- 两页删除成功后清空勾选、重载数据、页码回夹；无数据时批量删除与清空按钮禁用。
- **BREAKING**（外部可见）：删除报告后，该报告在报告台账、任务卡「报告」按钮与 BUG 单报告入口同时消失，`document` / `media` 接口返回 404。
- 清空不加权限门槛（与任务清单「调试 · 清空」的现状一致，全库生效）。

## 关联文档

（无）：无 PRD 单号，需求来自本次对话的清理诉求。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`: 报告产物可删除 / 清空——新增两个接口、产物删除白名单、定位解绑后文档与媒体接口返回 404、不得留下可见但打不开的行。
- `report-ai-task-list`: 报告台账新增勾选列、`删除所选` 与 `调试 · 清空`；删除后行消失且概览计数同步；台账数据列仍为六列（勾选列不计入）。
- `ai-task-list`: 任务清单新增勾选列与 `删除所选`；批量删除与单条删除语义一致（含媒体与排队任务处理）。

## Impact

- 后端：`backend/apps/report_generator/**`（新增产物删除模块、两个视图与路由）、`backend/apps/task_list/{api,views,urls}.py`、`backend/apps/ai_assistant/api.py`；`openspec/openapi.yaml` 基线需重生成。
- 前端：`modules/report-generator/{index.vue,index.style.css,api.ts,types.ts,composables/useReportInventory.ts}`、`modules/task-list/{components/TaskBoard.vue,components/TaskTableToolbar.vue(新),composables/useTaskList.ts,api/tasks.ts}`、`shared/types/ai.ts`。
- API：新增 3 个 `POST` 端点，信封仍为 `{status, data}`，路径带尾斜杠；无 DB 表结构变更（只更新 `Task.result` JSON 与 `AIAssistantMessage.report_id` 字段值）。
- 测试：`tests/report/integration/`、`tests/task/api/`、`frontend/tests/report-generator/p0`、`frontend/tests/task-list/p0`。
