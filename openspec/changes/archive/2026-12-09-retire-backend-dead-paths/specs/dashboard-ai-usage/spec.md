## MODIFIED Requirements

### Requirement: 仪表盘提供 AI 用量统计接口

系统 SHALL 在仪表盘统计接口的 `ai_usage` 中提供任务数量、输入 token、输出 token、合计 token、缓存命中 token、缓存命中率、平均每任务 token 与平台费用，且均分「今日 / 累计」。输入、输出、缓存命中与费用 MUST 来自 `ai_usage_records` 全表，MUST NOT 读取已删除的 `task_usage_hourly`，MUST NOT 按当前用户过滤账本行。今日 MUST 指 `occurred_at` 落在当前日期。任务数量 MUST 只计当前用户创建的 `assistant_sop` 任务，MUST NOT 改用账本调用次数，MUST NOT 计入其他用户创建的任务。平台费用 MUST 为已计价行的人民币费用之和，精度到小数点后 8 位；未计价行 MUST 另以 token 合计返回，MUST NOT 计入费用。MUST NOT 用任务上的 token 列或任务费用列作为这组数字。近 7 日的 Token 曲线与费用曲线 MUST 按同一账本、以 `occurred_at` 的日期分桶。

#### Scenario: 统计接口返回 AI 用量

- **WHEN** 用户请求仪表盘统计接口
- **THEN** 响应含 `ai_usage`，其 token、缓存命中、缓存命中率、平均每任务 token 与平台费用各含 `today` 与 `total`
- **AND** 平台费用来自账本已计价行，不来自小时表

#### Scenario: 缓存命中率除零

- **WHEN** 输入 token 总数为 0
- **THEN** 缓存命中率为 0，不报错

#### Scenario: 两个角色的费用并进同一份

- **WHEN** 同一任务的执行角色与验收角色各产生一笔已计价账本行
- **THEN** 平台费用等于这两笔之和，不按角色拆成两份账单

#### Scenario: 不可见智能体的用量仍进平台合计

- **WHEN** 账本中存在不属于当前查看者可见范围的已计价行
- **THEN** 该行的 token 与费用仍进入平台合计

#### Scenario: 未计价消耗单独可见

- **WHEN** 今日有 token 大于 0 且计价状态为未计价的账本行
- **THEN** 这些 token 出现在未计价合计中
- **AND** 平台费用不包含这些行

#### Scenario: 任务数量只计本人

- **WHEN** 当前用户与另一用户各创建了一条 `assistant_sop` 任务
- **THEN** 当前用户看到的任务数量只计自己创建的那一条
- **AND** 两条任务产生的账本 token 与费用都进入平台合计
