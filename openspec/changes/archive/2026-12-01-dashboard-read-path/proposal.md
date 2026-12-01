## Why

统计接口是仪表盘唯一的数据入口，也是全平台最重的只读端点：缓存未命中时一次请求约 30 条 SQL（`retire-dashboard-dead-data` 落地后约 25 条），其中 8 条按 `DATE(occurred_at)` 过滤 `ai_usage_records`——列被函数包裹后 `idx_usage_time` 用不上，每次未命中都退化成全表扫。端点已有 30 秒进程内聚合复用与 ETag/304，但**缓存只是把成本从每次请求挪到每 30 秒一次**，单次未命中仍是全表扫，且一次请求内部没有一致快照：字段由 25 条以上独立查询拼出来，同一响应里的 token 与任务数取自不同瞬间。用例项目卡的计数还依赖一条没有断言保护的隐含不变量（一个项目只落一张用例表），双表 JOIN 求和一旦遇到两类用例并存就会按笛卡尔积放大。

## What Changes

- 账本聚合改成「范围过滤 + 库内分桶」：过滤条件 MUST 落在 `occurred_at` 上（`>= ?` 与 `< ?`），MUST NOT 对列套 `DATE()` / `TruncDate()` 之类的函数；日序列与今日逐小时同一改法。
- 查询收敛：`workflow_task_counts` 由两次调用合成一次；`ai_usage` 的已计价/未计价 × 今日/累计四组聚合合成一次条件聚合；7 日 Token 序列由 3 条查询合成 1 条；执行成功/失败汇总由 2 条合成 1 条；非运营身份不再统计用户数。
- 单次请求的 SQL 预算从「≤25 条」收紧到「缓存未命中 ≤15 条、命中 0 条」，进程内耗时从 1.5 秒收紧到 1.2 秒。
- 单次响应的全部聚合 MUST 来自同一数据库快照（同一事务内完成），消除字段间的时刻错位。
- 请求合并窗口统一为 30 秒（与前端轮询对齐），窗口内重复请求复用同一次聚合，`last_updated` 反映聚合时刻而非响应时刻；内容未变时由 `dashboard-load-performance` 现有的 ETag/304 要求短路，不再回传响应体。
- 用例项目卡计数按项目 `library_kind` 只取对应那张用例表，MUST NOT 用两张用例表 JOIN 后求和；补「两类用例同时存在」场景（结果为两表之和，不是乘积）。

## 关联文档

PRD-平台总需求（仪表盘性能与口径章节）。本变更不新增接口、不改响应结构（`retire-dashboard-dead-data` 已收缩字段），只改取数方式与查询预算。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `dashboard-load-performance`: 新增查询预算与一致性要求（预算收紧、索引可用、同一快照、请求合并）
- `dashboard-case-project-cards`: 用例卡计数改为按 `library_kind` 取单表，并补「两类用例并存」场景

## Impact

- 后端：`backend/apps/dashboard/{ai_usage.py,views.py}`、`backend/apps/case_manager/api_projects.py`（计数改为按 kind 分支，或由 dashboard 侧按 kind 注解）
- 接口：路径、响应结构、字段含义均不变；仅 `last_updated` 的语义细化为「聚合时刻」
- 测试：`tests/dashboard/api/**` 增加 SQL 条数与查询计划守护；`frontend/tests/dashboard/**` 无需改动
- 前端：无改动（轮询节奏与渲染不变）
