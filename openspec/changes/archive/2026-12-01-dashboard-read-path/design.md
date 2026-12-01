## Context

见 proposal.md - Why。方案依赖的现状事实：

1. 缓存未命中时一次统计请求 23 条 SQL（设备 1、用例 1、任务统计 2×2、`ai_usage` 4、平台计数 4、7 日序列 2、执行柱 1、今日逐小时 1、执行汇总 2、最近任务 1、平台动态 1、运营判定 1）；`usage_ledger` 的 5 条与 `archived_hourly_cost` 的 1 条已由已归档的 `retire-dashboard-dead-data` 删除。本变更的预算（≤15／≤14）以**当前 23 条**为基线测量，预计落地后 15（运营）／14（普通，均含运营判定的 1 条）。
2. 账本查询的实际 SQL 形状为 `WHERE DATE(occurred_at) >= ? GROUP BY DATE(occurred_at)`，`idx_usage_time` 不可用；`ai_usage_records` 现有索引：`idx_usage_time`（`occurred_at`）、`idx_usage_model_time`、`idx_usage_category`、`idx_usage_source`。
3. 用例计数在 `CaseProject.objects.annotate(case_count=Count("automation_cases") + Count("functional_cases"))`，实测 SQL 为双 `LEFT OUTER JOIN` + `GROUP BY`，当前只靠「一个项目只落一张用例表」的调用侧约定才正确。
4. `list_projects()` 同时服务 `/api/cases/projects` 与仪表盘用例卡，改动必须保持两边计数一致。
5. 数据库为 SQLite（`USE_TZ=False`、`TIME_ZONE=Asia/Shanghai`）；Redis 已退役，无跨进程缓存可用。
6. 统计接口已具备 30 秒进程内聚合复用、per-key 锁与 ETag/304（`c0d01f3f`），主规格 `dashboard-load-performance` 也已登记 ETag 要求；本变更复核其窗口与缓存键，并把「未命中那一次的 25 条 SQL」真正降下来，不重复建设传输层。

## Goals / Non-Goals

**Goals:**

- 账本过滤走索引；单次请求 SQL ≤15（运营身份）／≤14（普通身份）；进程内 ≤1.2 秒。
- 单次响应来自同一数据库快照。
- 同一进程在 30 秒窗口内重复请求只聚合一次（窗口不小于前端轮询间隔）。
- 用例卡计数由「隐含不变量」变成「按 `library_kind` 显式取表」，两类用例并存时仍正确。

**Non-Goals:**

- 不引入物化读模型、不新建统计表、不加 Redis/外部缓存。
- 不改前端轮询节奏（30 秒）、不改响应结构（字段收缩由 `retire-dashboard-dead-data` 负责）。
- 不改任务与用例的作用域口径（平台级任务、按人用例保持现状）。
- 不动 `ai_usage_records` 的写入路径与计价逻辑。

## Decisions

1. **范围过滤 + 库内分桶，而不是把行拉回 Python 分桶。** `WHERE occurred_at >= start AND occurred_at < end` 可命中索引；日/小时分桶仍用 `TruncDate`/`TruncHour` 放在 `GROUP BY`，作用在过滤后的小结果集上，代价可控。备选「按天发 7 条查询」SQL 数超预算；备选「全拉回 Python」在 4 千行规模下就已是 4 千次对象构造。
2. **条件聚合替代多次聚合。** `Sum(..., filter=Q(occurred_at__gte=today))` 一次拿到今日/累计 × 已计价/未计价四组数，替代现在的 4 条；未计价 token 也用同一查询的 `filter=Q(pricing_status="unpriced")` 分支，顺带消除「今日口径与累计口径分别实现」的偏差。任务统计同理：状态桶与今日新增由同一条分组查询的过滤计数产出，不再单独发一次今日 `count()`。
3. **快照用 `transaction.atomic()` 包住整个聚合。** SQLite 的读事务提供一致快照；若未来换 PostgreSQL，需要在连接级设 `REPEATABLE READ`，否则 READ COMMITTED 下仍可能跨语句漂移。这一条作为已知假设写进风险。
4. **请求合并用进程内 `dict` + `threading.Lock` + 30 秒 TTL（与轮询对齐），键为 `(user_id, is_operator)`。** 理由是 Redis 已退役、`locmem` 在多 worker 下同样不共享，用项目内 dict 与 `locmem` 语义等价但没有额外依赖；缓存的是**聚合结果**而不是响应对象，避免把用户身份相关字段一起冻住。备选「Django cache 框架」被否决：当前没有配置 cache backend，引入等于给一个端点加一层基础设施。
5. **用例计数用 `Subquery` 按 `library_kind` 取单表。** `Case(When(library_kind=AUTOMATION, then=Subquery(automation count)), default=Subquery(functional count))` 保持 1 条 SQL；备选「两个分组查询再合并」是 2 条 SQL、更直白，但会挤占预算。`_case_count()` 的兜底分支保留，供未注解路径使用。
6. **`last_updated` 改为聚合时刻。** 命中合并窗口时，响应里的时间不再跳动，前端「最近更新」与数据严格对应；这一点与规格新增段落一致。

## 模块防火墙自检

- 跨 App import：用例计数改动落在 `case_manager/api_projects.py`（本 App 内）；dashboard 只通过 `list_projects()` 读取，不新增越界 import。
- 写库：本变更不新增任何 INSERT/UPDATE/DELETE；缓存是进程内内存，不落库。
- 边界：`dashboard` 仍只读；`transaction.atomic()` 只用于读一致，不产生写事务。
- 前端：无改动。

## Risks / Trade-offs

- **[SQLite 快照语义不可移植]** → 设计显式记录：换 PG 需改隔离级别；测试里用「并发写入 + 一次响应自洽」的场景守住结果，而不是守住实现。
- **[进程内缓存多 worker 不共享，命中率随 worker 数下降]** → 缓存只为削峰，错失只影响性能不影响正确性；TTL 30 秒与轮询对齐，陈旧上界一个轮询周期；内容未变时由 `dashboard-load-performance` 既有的 ETag/304 要求短路，不会重复传输与映射。
- **[`list_projects` 同时服务用例页，计数语义变化可能影响用例列表]** → 计数语义不变（同一项目两类用例并存时从乘积变成正确和），补 `tests/case_manager` 的灰盒断言；这是修 bug，不是改口径。
- **[`TruncDate` 分组仍有排序开销]** → 结果集被范围过滤后只有个位数到百级行；若日后账本上到十万级，再考虑按日预聚合表（已在 Non-Goals 排除）。
- **[预算 14/15 是数出来的，不是测出来的]** → 任务里要求加「SQL 条数断言」，用 `django.test.utils.CaptureQueriesContext` 固定上限，避免下次悄悄回涨。

## Migration Plan

1. 先改用例计数（影响面最小、可独立验证）。
2. 再改账本聚合与查询合并，最后加请求合并缓存。
3. 回滚：按提交逐条 `git revert`；无 schema 变更、无数据迁移、无缓存需要清理（进程内 dict 随进程消失）。
