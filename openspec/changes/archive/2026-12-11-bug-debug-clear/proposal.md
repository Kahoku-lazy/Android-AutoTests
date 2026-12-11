## Why

BUG 台账只能逐条改状态，没有清空入口：联调与回归会不断从失败任务自动登记 BUG 单，测完留下一批测试数据污染「BUG 概览 / 分布 / 归属」统计。任务清单与测试报告已有同款「调试 · 清空」，BUG 单缺同一个收口动作。

## What Changes

- 新增 `POST /api/bugs/clear/`：删除全部 BUG 单，返回 `{deleted}`；与任务清单、测试报告的清空同为全库、不加额外门槛。
- BUG 台账筛选行新增「调试 · 清空」按钮（危险二次确认），清空后重载列表、概览计数、分类分布与归属统计，并清空勾选。
- 清空后仍可用既有「同步历史错误」从任务重新补录，确认文案 MUST 提示这一点，避免误以为数据永久丢失。

## 关联文档

（无）：内部调试收口能力，无 PRD 单号。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `bug-ticket-management`: 新增 BUG 台账清空能力——清空接口、全库语义、清空后可补录、列表与统计同步刷新。

## Impact

- 后端：`backend/apps/bug_manager/{api.py,views.py,urls.py}`；`openspec/openapi.yaml` 基线需重生成。
- 前端：`modules/bug-manager/{api.ts,composables/useBugList.ts,index.vue,constants.ts}`。
- API：新增 1 个 `POST` 端点，信封仍为 `{status, data}`，路径带尾斜杠；无 DB 表结构变更。
- 测试：`tests/bug_ticket/api/`、`frontend/tests/bug-manager/p0/`。
