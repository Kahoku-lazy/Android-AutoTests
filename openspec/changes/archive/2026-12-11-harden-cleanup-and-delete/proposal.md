## Why

上轮 Open Code Review 复审发现：报告删除接口信任客户端传来的 `task_id`，伪造或不匹配时会「删了文件却不解绑定位」（台账留幽灵行）、可删掉正在运行的 run、且没有任何可见性校验；批量删任务按 id 直取、可越权删他人任务；报告/任务清空缺少目录白名单与数量上限；新接口的 OpenAPI summary 被通用规则标成「任务」。

## What Changes

- 报告删除（SOP + 智能体）改为**服务端按 locator 反查**归属，客户端只提供定位、不再提供/信任 `task_id`；只允许删除终态任务的报告，运行中一律拒绝。
- 定位反查命中 0 条、或产物删除成功后定位解绑 0 条，该条计 `failed`，不再出现「文件没了、行还在」。
- 报告清空：产物删除有失败时，只解绑本次真正删掉产物的报告；`clear_reports()` 增加运行目录名白名单（`YYYYMMDD_HHMMSS[_N]`），非报告目录跳过。
- 任务批量删除：按 `visible_tasks(user_id)` 过滤（修掉按 id 越权），逐条隔离异常，`ids` 校验为正整数、去重、上限 200。
- 报告批量删除：`items` 去重、上限 200。
- `detach_report_locators()` 改 `bulk_update`，避免上千任务时 N 次写库。
- `api_docs.py::OVERRIDES` 补 4 条，修正 `/api/reports/delete|clear/`、`/api/bugs/clear/`、`/api/tasks/delete/` 的 OpenAPI summary。
- 前端：结论在 `ok` 缺失时回退到 `verdict` 原文；子目标耗时为 0 时不渲染「0s」。

## 关联文档

（无）：来自本轮代码审查结论，无 PRD 单号。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`: 删除/清空的定位与授权口径——服务端派生归属、只允许终态、零解绑算失败、部分失败只解绑成功项、目录白名单。
- `ai-task-list`: 批量删除按可见范围过滤、逐条隔离、`ids` 类型与数量校验。

## Impact

- 后端：`backend/apps/task_list/{api.py,views.py,views_report_cleanup.py}`、`backend/apps/ai_assistant/api.py`、`backend/shared/api_docs.py`、`engines/backend_bridge/reports/artifacts.py`。
- 前端：`modules/report-generator/viewer/{index.vue,ReportTree.vue}`。
- 契约：`openspec/openapi.yaml` 重生成。
- 测试：`tests/report/integration/test_report_delete_api.py`、`tests/task/api/test_task_bulk_delete.py`、`frontend/tests/report-generator/p0/report-viewer.spec.ts`。
