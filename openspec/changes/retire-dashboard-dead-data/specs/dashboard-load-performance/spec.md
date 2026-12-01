## ADDED Requirements

### Requirement: 统计响应字段

`GET /api/dashboard/stats/` 的顶层字段 MUST 固定为 `devices`、`cases`、`assistants`、`workflows`、`runs`、`ai_usage`、`charts`、`execution_summary`、`recent_tasks`、`recent_activities`、`last_updated`、`system_status`，运营身份另含 `ops`。`recent_activities` MUST 保留：首屏最近动态由统计接口一并返回，历史翻页仍走 `/api/dashboard/activities/`。响应 MUST NOT 再包含 `usage_ledger`；`ai_usage` MUST NOT 再包含 `by_role`、`agents`、`archived_hourly_cost`；`charts.ai_tokens` MUST NOT 再包含 `voice_by_model`。

#### Scenario: 顶层字段清单固定

- **WHEN** 客户端请求仪表盘统计接口
- **THEN** 顶层字段恰为上文列出的 12 个（运营身份 13 个）
- **AND** 不存在 `usage_ledger` 键

#### Scenario: 首屏动态来自统计响应

- **WHEN** 客户端请求统计接口且最近有工作流任务
- **THEN** 响应含 `recent_activities`，页面的「最近动态」直接渲染它
- **AND** 历史弹窗仍请求 `/api/dashboard/activities/`

#### Scenario: 死字段不再出现

- **WHEN** 检查响应中的 `ai_usage` 与 `charts.ai_tokens`
- **THEN** `ai_usage` 不含 `by_role`、`agents` 与 `archived_hourly_cost`
- **AND** `charts.ai_tokens` 不含 `voice_by_model`

## REMOVED Requirements

### Requirement: 统计接口只读一次智能体且不取头像

**Reason**: 仪表盘已不再读取智能体列表，智能体用量卡随之删除，该要求失去约束对象；原要求里的 SQL 条数与耗时预算属于读路径性能，由后续变更 `dashboard-read-path` 以新的预算要求承接。

**Migration**: 响应字段清单由本变更新增的「统计响应字段」承接；查询预算在 `dashboard-read-path` 落地前保持现状（当前基线约 30 条，已超出原 25 条预算，属该变更要修的问题）。

### Requirement: 用量汇总单次聚合

**Reason**: 该批量汇总只为 `usage_ledger` 字段服务；字段删除后 `usage_dashboard()` 与 `usage_summary()` 均无调用方，汇总路径整体删除。

**Migration**: 需要用量按分类或来源汇总时，按「账本是平台费用的唯一汇总源」在 `usage_ledger.api` 重建单一条件聚合入口，并由首个真实消费者带场景重新立项，不复活五口径批量接口。
