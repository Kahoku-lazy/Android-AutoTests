## MODIFIED Requirements

### Requirement: 统计响应顶层字段

`GET /api/dashboard/stats/` 的响应 MUST 只包含以下顶层字段：`devices`、`cases`、`assistants`、`workflows`、`runs`、`models`、`ai_usage`、`charts`、`recent_activities`、`last_updated`、`system_status`。`models` MUST 对全部登录身份返回，其键恰为 `total`。`cases` MUST NOT 含 `enabled` 字段。响应 MUST NOT 含 `ops` 键（不是 `null`），也 MUST NOT 含 `execution_summary`、`recent_tasks`。

#### Scenario: 普通身份字段清单

- **WHEN** 用户请求统计接口
- **THEN** 顶层键恰为上文列出的 11 个
- **AND** `cases` 的键恰为 `total` 与 `breakdown`，不存在 `enabled`
- **AND** `models` 的键恰为 `total`

#### Scenario: 运营身份多一个 ops

- **WHEN** 运营或超管请求统计接口
- **THEN** 响应顶层与普通身份完全一致，不再多出 `ops`
- **AND** 两侧都不存在 `ops` 键

### Requirement: 字段类型与时间格式

`devices`、`cases`、`assistants`、`workflows`、`runs`、`models` 与 `ai_usage` MUST 为对象，其中的计数字段 MUST 为整数；`cases.breakdown` 与 `recent_activities` MUST 为数组，`recent_activities` 的元素 MUST 含 `type`、`action`、`time`，MAY 含 `status` 与 `detail`；`charts` MUST 为对象且含 `ai_tokens`、`deepseek_cost`、`workflow_progress` 三个键；`last_updated` MUST 为 `YYYY-MM-DD HH:MM` 格式的本地时间字符串。

#### Scenario: 计数字段是整数

- **WHEN** 检查响应中的 `devices.online`、`runs.active`、`models.total`
- **THEN** 这些值均为整数，不是字符串或小数

#### Scenario: 时间字段格式

- **WHEN** 响应返回 `last_updated`
- **THEN** 其值为 `YYYY-MM-DD HH:MM` 格式
- **AND** 该时刻与本次聚合一致（见 `dashboard-load-performance` 的合并窗口要求）
