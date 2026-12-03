# dashboard-load-performance Specification

## Purpose
约束仪表盘的加载预算：一个页面只允许一个轮询、慢请求不得叠加、统计接口不重复读取大字段，用量汇总一次聚合算完，保证打开页面能在一两秒内出数而不是十几秒。

## Requirements

### Requirement: 仪表盘只挂一个轮询且请求不叠加

仪表盘页面 MUST 只注册一个静默轮询定时器；轮询间隔 MUST NOT 小于 15 秒。上一轮刷新尚未返回时，下一次触发 MUST 被跳过，MUST NOT 并发发出新的统计数据请求。页面隐藏时 MUST 暂停轮询，回到可见时 SHALL 立即补一次。

#### Scenario: 页面只挂一个定时器

- **WHEN** 用户打开仪表盘并停留
- **THEN** 每个轮询周期只发出一次统计数据请求与一次活动请求
- **AND** 不出现两个定时器各发一遍、请求量翻倍的情况

#### Scenario: 慢请求不叠加

- **WHEN** 上一次静默刷新尚未返回，下一次轮询触发
- **THEN** 本轮被跳过，不发起新请求
- **AND** 上一次返回后按正常节奏继续

#### Scenario: 隐藏暂停、回来自动补

- **WHEN** 页面切到后台超过一个周期后切回
- **THEN** 后台期间不轮询
- **AND** 回到可见时立即补一次

### Requirement: 统计接口的条件请求

`GET /api/dashboard/stats/` SHALL 在响应头返回 `ETag`，其值 MUST 只由响应内容决定（同一内容必得同一 `ETag`）。请求带 `If-None-Match` 且与当前内容一致时，接口 MUST 返回 304 且响应体为空，MUST NOT 重复序列化聚合结果。前端收到 304 时 MUST 跳过响应映射与状态写入。

#### Scenario: 内容未变时不回传响应体

- **WHEN** 客户端携带上一次响应给出的 `If-None-Match` 再次请求统计接口，且期间没有数据变化
- **THEN** 接口返回 304
- **AND** 响应体为空

#### Scenario: 内容变化后返回新内容

- **WHEN** 数据发生变化后客户端携带旧的 `If-None-Match` 请求
- **THEN** 接口返回 200 与新的 `ETag`
- **AND** `If-None-Match` 与新内容不一致

### Requirement: 聚合复用与单飞

同一进程中，同一 `(user_id, 是否运营)` 的统计请求 MUST 在窗口内复用上一次聚合结果；窗口默认 30 秒，MUST 不小于前端的 30 秒轮询间隔。窗口内并发的多个未命中请求 MUST 只触发一次聚合，其余请求 MUST 等待并复用该次结果。不同用户的请求 MUST NOT 共用聚合结果。

#### Scenario: 窗口内重复请求不再聚合

- **WHEN** 同一用户在聚合窗口内连续请求两次统计接口
- **THEN** 第二次请求不执行聚合查询
- **AND** 两次响应的 `last_updated` 相同

#### Scenario: 并发未命中只聚合一次

- **WHEN** 同一用户在窗口过期后同时发起三个统计请求
- **THEN** 聚合只执行一次
- **AND** 三个响应内容一致

#### Scenario: 用户之间不串味

- **WHEN** 两个用户在同一窗口内先后请求
- **THEN** 各自拿到与自己身份一致的 `cases.breakdown` 与 `ops` 字段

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

### Requirement: 统计查询预算与一致性

`GET /api/dashboard/stats/` 的单次请求 SHALL 在同一数据库快照内完成全部聚合，MUST NOT 让同一响应里的不同字段来自不同时刻。缓存未命中时单次请求的 SQL 条数 MUST NOT 超过 15 条，进程内耗时 MUST NOT 超过 1.2 秒；命中进程内合并窗口时，聚合相关 SQL 条数 MUST 为 0。对 `ai_usage_records` 的过滤 MUST 使用 `occurred_at` 上的范围比较，MUST NOT 对列套用日期函数；查询计划 MUST 命中 `idx_usage_time`，MUST NOT 退化为对整表的顺序扫描。同一进程内 30 秒窗口（与前端轮询间隔对齐）的重复请求 MUST 复用同一次聚合结果，此时 `last_updated` MUST 为该次聚合的时刻；内容未变时 MUST 由现有 ETag/304 要求短路，MUST NOT 重复序列化响应体。

#### Scenario: 查询预算与耗时

- **WHEN** 在约 20 个任务、4 千条用量记录的数据规模下请求统计接口且缓存未命中
- **THEN** 单次请求 SQL 条数不超过 15 条
- **AND** 进程内耗时不超过 1.2 秒

#### Scenario: 账本过滤走索引

- **WHEN** 检查统计请求中针对 `ai_usage_records` 的查询计划
- **THEN** 过滤条件为 `occurred_at >= ?` 形式的范围比较
- **AND** 查询计划命中 `idx_usage_time`，不出现 `SCAN ai_usage_records`

#### Scenario: 同一响应来自同一快照

- **WHEN** 在持续写入账本行的同时请求统计接口
- **THEN** 响应内部自洽：`ai_usage.total_tokens.today` 等于 `charts.today_usage.tokens` 中非空项之和
- **AND** `ai_usage.total_tokens.today` 等于 `ai_usage.input_tokens.today` 与 `ai_usage.output_tokens.today` 之和
- **AND** 连续 20 次请求均满足上述两条

#### Scenario: 三十秒窗口内的重复请求被合并

- **WHEN** 同一进程在 30 秒内收到两次统计请求
- **THEN** 第二次请求不再执行聚合查询
- **AND** 两次响应的 `last_updated` 相同
