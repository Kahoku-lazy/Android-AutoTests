# dashboard-stats-contract Specification

## Purpose

定义仪表盘统计接口对外承诺的字段集合、类型、可空性与作用域，让后端实现、前端类型与接口文档指向同一份契约；任何一侧改字段都必须先让另一侧红。

## Requirements

### Requirement: 统计响应顶层字段

`GET /api/dashboard/stats/` 的响应 MUST 只包含以下顶层字段：`devices`、`cases`、`assistants`、`workflows`、`runs`、`ai_usage`、`charts`、`execution_summary`、`recent_tasks`、`recent_activities`、`last_updated`、`system_status`；运营身份另含 `ops`。`cases` MUST NOT 含 `enabled` 字段。非运营身份的响应 MUST NOT 含 `ops` 键（不是 `null`）。

#### Scenario: 普通身份字段清单

- **WHEN** 普通用户请求统计接口
- **THEN** 顶层键恰为上文列出的 12 个
- **AND** `cases` 的键恰为 `total` 与 `breakdown`，不存在 `enabled`

#### Scenario: 运营身份多一个 ops

- **WHEN** 运营或超管请求统计接口
- **THEN** 顶层多出 `ops`，其键恰为 `users` 与 `models`
- **AND** 普通身份响应中不存在 `ops` 键

### Requirement: 字段类型与时间格式

`devices`、`cases`、`assistants`、`workflows`、`runs`、`execution_summary` 与 `ops` MUST 为对象，其中的计数字段 MUST 为整数；`cases.breakdown`、`recent_tasks` 与 `recent_activities` MUST 为数组，`recent_tasks` 的元素 MUST 含 `id`、`title`、`case_label`、`status`、`time`，`recent_activities` 的元素 MUST 含 `type`、`action`、`time`；`charts` MUST 为对象且含 `execution`、`ai_tokens`、`deepseek_cost`、`today_usage` 四个键；`last_updated` MUST 为 `YYYY-MM-DD HH:MM` 格式的本地时间字符串。

#### Scenario: 计数字段是整数

- **WHEN** 检查响应中的 `devices.online`、`runs.active`、`execution_summary.passed`
- **THEN** 三者均为整数，不是字符串或小数

#### Scenario: 时间字段格式

- **WHEN** 响应返回 `last_updated`
- **THEN** 其值为 `YYYY-MM-DD HH:MM` 格式
- **AND** 该时刻与本次聚合一致（见 `dashboard-load-performance` 的合并窗口要求）

### Requirement: 系统状态如实反映设备可用性

`system_status` MUST 为 `normal` 当且仅当 `devices.online` 大于 0；否则 MUST 为 `no_devices`。设备表为空时 MUST 返回 `no_devices`，MUST NOT 返回 `normal`。仪表盘页脚 MUST 按该值显示「正常运行」或「无设备连接」。

#### Scenario: 无设备不再显示正常

- **WHEN** 平台没有任何已登记设备
- **THEN** 响应中 `system_status` 为 `no_devices`
- **AND** 页脚显示「无设备连接」

#### Scenario: 有在线设备

- **WHEN** 至少一台设备处于 `ONLINE` 或 `BUSY`
- **THEN** 响应中 `system_status` 为 `normal`
- **AND** 页脚显示「正常运行」

### Requirement: 契约可机器校验且前端类型同源

统计响应 MUST 由后端的序列化契约（DRF Serializer）描述并出现在 `/api/schema/` 中，字段名、类型与可空性 MUST 可被工具读取；MUST NOT 只声明为无类型对象。前端响应类型 MUST 与该契约的字段集合一致，并 MUST 由一条自动化守护用例比对两侧。

#### Scenario: Swagger 展示具体字段

- **WHEN** 打开 `/api/swagger/` 并展开仪表盘统计接口
- **THEN** 响应示例中可以看到 `devices`、`cases`、`ai_usage` 等具体字段与类型
- **AND** 不再是空的「对象」占位

#### Scenario: 前端类型漂移会被拦住

- **WHEN** 后端契约新增或删除一个字段，而前端类型未同步
- **THEN** 契约守护用例失败并指出缺失或多余的字段
- **AND** 两侧一致时用例通过

### Requirement: 任务统计口径单一实现

仪表盘的 `runs.active`、`runs.pending` 与 `ai_usage.task_count` MUST 由 `task_list` 模块的同一份任务统计实现产出，MUST NOT 在 `dashboard` 内另写一套按状态的计数。同一批任务下，仪表盘与任务清单展示的任务总数、运行中数 MUST 相等。

#### Scenario: 两处数字一致

- **WHEN** 同一批 `assistant_sop` 任务分别被仪表盘统计与任务清单统计
- **THEN** 两处的任务总数相等
- **AND** 运行中与排队数相等

#### Scenario: 状态口径不各自解释

- **WHEN** 一批任务里含 `completed`、`failed`、`interrupted`、`cancelled`、`running`、`pending` 六种状态
- **THEN** 「运行中」只计 `running`，「排队」只计 `pending`
- **AND** 两处实现对这些状态的归属没有分歧
