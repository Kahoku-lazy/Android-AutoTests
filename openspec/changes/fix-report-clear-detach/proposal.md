## Why

「调试 · 清空」点完列表还有 40 条报告。原因是解绑依据取的是「磁盘上删掉了什么」：`clear_reports()` 只认 `YYYYMMDD_HHMMSS` 形状的目录，而智能体报告目录是 `assistants/<assistant>/<thread>/<report>`、线程目录是十六进制；产物早已不在磁盘上时，`removed` 为空，`detach_reports()` 从未被调用，`AIAssistantMessage.report_id` 留在库里，列表（由库派生）永远清不掉。

## What Changes

- 清空改为**以库为准解绑**：先取库里现存的报告定位（智能体 `(assistant, thread, report)`、SOP `(run, name)`），逐个删产物；产物不存在视为「已删」，删除报错才计入失败并保留该条定位。
- 解绑不再依赖「磁盘删了什么」：成功（或本就缺失）的定位一律调用 `detach_reports` / `detach_report_locators`。
- `deleted` 语义明确为「解绑的报告份数」，`failed` 为「产物删除失败份数」。
- 保留孤儿目录清扫（磁盘有、库里没有的运行目录仍会被删），但它不再决定解绑。

## 关联文档

无 PRD 需求编号：来自需求方对 `/reports` 点「调试 · 清空」后列表不空的反馈（`temps/verify_report_clear.mjs` 复现）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `report-document-viewer`: 「报告清空」——补充「解绑以库为准、产物缺失必须视为已清理」的行为与场景。

## Impact

- `backend/apps/ai_assistant/api.py`：新增 `report_locator_triples()`（去重的助手报告定位）。
- `backend/apps/task_list/api.py`：新增 `report_locator_pairs()`（去重的 SOP 报告定位）。
- `backend/apps/task_list/views_report_cleanup.py`：`ReportClearAPIView` 改为按定位逐条清理并解绑。
- 测试：`tests/report/integration/test_report_delete_api.py` 增加「产物已缺失仍能清空」用例。
- 无前端改动、无接口契约变化（返回结构不变）。
