## MODIFIED Requirements

### Requirement: 统计响应字段

`GET /api/dashboard/stats/` 的顶层字段与 `charts` 子键 MUST 固定，已退役的字段 MUST NOT 复活。`recent_activities` MUST 保留：首屏最近动态由统计接口一并返回，历史翻页仍走 `/api/dashboard/activities/`。

#### Scenario: 顶层字段清单固定

- **WHEN** 客户端请求仪表盘统计接口
- **THEN** 顶层字段恰为 11 个：`devices`、`cases`、`assistants`、`workflows`、`runs`、`models`、`ai_usage`、`charts`、`recent_activities`、`last_updated`、`system_status`
- **AND** 不存在 `usage_ledger`、`ops`、`execution_summary`、`recent_tasks` 键

#### Scenario: 首屏动态来自统计响应

- **WHEN** 客户端请求统计接口且最近有工作流任务
- **THEN** 响应含 `recent_activities`，页面的「最近动态」直接渲染它
- **AND** 历史弹窗仍请求 `/api/dashboard/activities/`

#### Scenario: 死字段不再出现

- **WHEN** 检查响应中的 `ai_usage` 与 `charts.ai_tokens`
- **THEN** `ai_usage` 不含 `by_role`、`agents` 与 `archived_hourly_cost`
- **AND** `charts.ai_tokens` 不含 `voice_by_model`

#### Scenario: 图表键只剩三个

- **WHEN** 检查响应中的 `charts`
- **THEN** 其键恰为 `ai_tokens`、`deepseek_cost`、`workflow_progress`
- **AND** 不存在 `execution` 与 `today_usage`
