## ADDED Requirements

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
