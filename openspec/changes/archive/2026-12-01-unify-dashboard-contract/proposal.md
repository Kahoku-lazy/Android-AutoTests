## Why

仪表盘统计接口的契约是手抄出来的：后端只有 `@extend_schema(responses=OpenApiTypes.OBJECT)`（Swagger 里是一个没有字段的对象），前端 `shared/types/dashboard.ts` 是同一份响应的第二份手写描述。于是字段改名不会有人报错，只会安静地变成默认值。同一个响应里还有两处不诚实的字段：`cases.enabled` 恒等于 `cases.total`；`system_status` 在「一台设备都没有」时返回 `normal`。同一批任务的统计也有两份实现（`task_list.api.task_stats` 与 `dashboard.ai_usage.workflow_task_counts`），两处数字可以分叉。

## What Changes

- 新增契约能力 `dashboard-stats-contract`：统计响应的字段、类型、可空性与作用域有可机器校验的定义。
- 后端用 DRF Serializer 描述统计响应并接到 `@extend_schema`，`/api/schema/` 能展示具体字段类型；前端类型与契约做集合级守护（改一边另一边会红）。
- **BREAKING**：删除 `cases.enabled`（恒等于 `cases.total`，没有独立语义）。
- `system_status` 语义修正：MUST 为 `normal` 当且仅当至少一台设备处于 `ONLINE` 或 `BUSY`；设备表为空时 MUST 为 `no_devices`，不再返回 `normal`。
- 任务统计收敛为单一实现：仪表盘复用 `task_list.api.task_stats`，`runs.active` / `runs.pending` / `ai_usage.task_count` 由同一份计数产出，删除 `workflow_task_counts`。
- 前端 `DashboardRawData` 与显示态类型按契约收敛，不再保留「后端已不存在」的可选字段。
- 范围外（本变更明确不动）：`/api/cases/stats/` 的伪 `enabled`/`disabled`、`/api/tasks/stats/` 的 `agents: []` 残留字段——两者前端均无调用，另立变更处理。

## 关联文档

PRD-平台总需求（仪表盘口径）与 `backend/AGENTS.md` §1.3 契约规则（响应信封、snake_case、改路径或字段必须双边同步）。本变更不改路径、不改鉴权，只固化响应形状并修两个不诚实字段。

## Capabilities

### New Capabilities

- `dashboard-stats-contract`: 仪表盘统计接口对外承诺的字段集合、类型、可空性与作用域，以及「字段改动必须双边同步」的校验方式

### Modified Capabilities

（无：`cases.enabled` 与 `system_status` 此前没有规格，由新能力统一承诺）

## Impact

- 后端：`backend/apps/dashboard/{views.py,ai_usage.py}`、新增 `backend/apps/dashboard/serializers.py`、`backend/apps/task_list/api.py`（`task_stats` 增加可选 `since`）
- 接口：`/api/dashboard/stats/` 删除 `cases.enabled`，`system_status` 取值语义变化（**BREAKING**，仅影响本仓前端）
- 前端：`shared/types/dashboard.ts`、`composables/useDashboardStats.ts`（映射收敛）
- 测试：新增契约守护（`tests/arch/unit`）+ 后端 serializer 用例；`tests/dashboard/api/**` 调整
- 文档：`/api/swagger/` 的仪表盘统计由「对象」变成带字段的 schema
