## Context

报告台账行不是扫目录得出的：`report_inventory.build_report_inventory()` 里 SOP 行读 `Task.result` 的 `report_run` / `report_name`（`_fetch_sop_candidates()` 只按终态筛任务，没有用户过滤），智能体行读 `AIAssistantMessage.report_id`。因此「只删文件」会让行继续存在、点开 404。

产物根在 `engines/backend_bridge/reports/paths.py`：`REPORT_ROOT`（`logs/agents/backend_bridge`）与 `ASSISTANT_LOG_ROOT`（`logs/agents/assistants`）。单次 SOP 运行目录实测约 50MB（`aligned.json` 28MB + `.jsonl` 15MB + `raw.jsonl` 10MB + 媒体）。

现有能力：`GET /api/reports/`、`/api/reports/{run}/{name}/document|media`；任务侧已有 `POST /tasks/{id}/delete/`（`api.delete_task`：删行 + 删媒体 + 排队任务重派设备）与 `POST /tasks/clear/`（全库 `Task.objects.all().delete()`，无用户过滤、无门槛）。

前端 `AppTable` 支持 `columns[].type`（含 `selection`）、`reserve-selection`，并把 `$attrs` 透传给 `el-table`；`reportRowKey()` 已给出稳定唯一键。体积门禁要求 Vue 单文件 < 500 行，`TaskBoard.vue` 当前 445 行。

## Goals / Non-Goals

**Goals:**

- 一键删干净报告：产物消失、台账行消失、任务与 BUG 单报告入口消失，不留幽灵行。
- 两页可勾选多行批量删除，删除语义与既有单条删除一致。
- 接口一律 `POST` + `{status, data}` 信封 + 尾斜杠，OpenAPI 基线同步。

**Non-Goals:**

- 不做权限门槛（已确认与任务清单「调试 · 清空」一致，全库生效）。
- 不删任务来"删报告"，不改 `Task` 表结构。
- 不改 `/tasks/clear/` 现有语义，不做回收站或软删。
- 不做行内单条删除（报告台账操作列保持「查看报告」）。

## Decisions

### D1 删除 = 删产物 + 解除定位，不删任务

- 备选 A（只删文件，台账按文件存在性过滤）：行能消失，但任务卡与 BUG 单仍挂着报告入口、点开 404，且清单每次请求要额外 stat。
- 备选 B（删任务）：会破坏任务历史与统计，越权。
- 选择：删产物 → 调对方 `api.py` 清定位。任务、状态、媒体都不动。

### D2 跨 App 写一律走对方 api.py

- `task_list/api.py::detach_report_locators(task_ids)`：逐个解析 `result` JSON，删掉 `report_run` / `report_name` 两个键，用既有 `dump_task_run_payload()` 写回，`save(update_fields=["result"])`。
- `ai_assistant/api.py::detach_reports(pairs)`：按 `(thread_id, report_id)` 批量 `update(report_id="")`，消息本体保留。

### D3 产物删除集中在 `report_generator/report_artifacts.py`

- 纯文件操作 + 路径校验，根来自 `engines.backend_bridge.reports`，视图不拼路径。
- SOP 白名单（按 `stem` 前缀匹配，避免误删同目录其它运行）：`<stem>.report.json`、`<stem>.jsonl`、`<stem>.raw.jsonl`、`<stem>.aligned.json`、`<stem>.html`，以及 `<stem>.report.media/`、`<stem>.aligned.media/`、`<stem>.raw.media/`。
- 智能体：直接删 `ASSISTANT_LOG_ROOT/<assistant_id>/<thread_id>/<report_id>/`（该目录就是一次运行，含 `stream.jsonl`）。
- 幂等：文件或目录不存在视为成功，便于重复清空兜底残留。

### D4 逐条尽力并回报计数

单条顺序：删产物（幂等）→ 解绑定位（幂等）。单条异常只让 `failed` 加一，继续下一条；不做整体回滚（删文件不可回滚）。响应固定 `{deleted, failed}`，前端据此提示。

### D5 端点与路由

`POST /api/reports/delete/`（批量，body `items`）、`POST /api/reports/clear/`（全库）、`POST /api/tasks/delete/`（批量 `ids`）。集合级动作与既有 `/tasks/clear/`、`/tasks/{id}/delete/` 风格一致；`tasks/delete/` 与其它集合路由放在同一段，位于 `<int:task_id>/` 之前。

### D6 前端勾选与体积

- `AppTable` 首列 `{ type: "selection", width: 48, align: "center" }` + `reserve-selection`；`@selection-change` 通过 `$attrs` 直达 `el-table`。
- 报告台账 `row-key` 用 `reportRowKey`（函数）；任务清单 `row-key="id"`。
- 删除成功后 `tableRef.clearSelection()` → `load()` → 若 `currentPage > totalPages` 再 `goPage(totalPages)`（`usePagination` 的 `pagedItems` 在页数收缩后需要回夹）。
- 抽 `TaskTableToolbar.vue`（新建任务、工作流/状态筛选、删除所选、调试清空），把 `TaskBoard.vue` 压回 500 行以内。

### D7 计数同步

删除与清空后都重拉台账/任务与统计，KPI 卡与筛选计数随响应变化，前端不自减。

## 模块边界约束

- `report_generator` 写 `Task.result` 与 `AIAssistantMessage.report_id` 时只经对方 `api.py`，不直接 ORM 写对方表。
- 不 import 对方内部 service / runner；不新增自定义异常类（用 DRF `ValidationError` / `NotFound`）。
- 视图只调 `report_artifacts` 与对方 `api.py`，不自拼文件路径。
- `except` 分支必须有日志或 `noqa` 标记（`silent-except` 门禁）。

## Risks / Trade-offs

- [清空是全库、无门槛、无回收站] → 与任务清单现状一致（已确认）；确认文案写明「不可恢复」，响应回报删除条数。
- [运行中的 run 正在写盘] → 删除用 `missing_ok`，残留由下次清空兜底；不等待锁。
- [删智能体目录会连带删掉该次对话的 stream 日志] → 属预期（该目录即一次运行）；规格写明消息保留、只清 `report_id`。
- [报告台账本身不按用户过滤（既有事实）] → 本次不扩大范围去修，删除范围因此也是全库。
- [AppTable 勾选与分页组合] → 用 `reserve-selection` + `row-key`；空页选中项在删除后立即清空，避免"删完还留着幽灵勾选"。
- [`TaskBoard.vue` 体积] → 抽工具栏组件，先确认 `npx vue-tsc` 与 `vue-file-size` 门禁。

## Migration Plan

新增端点无数据迁移；`openspec/openapi.yaml` 用 `python -m manage spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 重生成后随单提交。回滚：移除三个路由与前端按钮即可，已删产物不可恢复。
