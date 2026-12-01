## Context

见 proposal.md - Why。方案依赖的现状事实：

1. `DashboardStatsAPIView` 用 `@extend_schema(responses=OpenApiTypes.OBJECT)`，`/api/schema/` 里没有字段；`backend/apps/dashboard/` 没有任何 serializer 文件。
2. 前端 `shared/types/dashboard.ts` 定义了三层类型：`DashboardRawData`（snake，后端形状）、`DashboardStats`（camel，页面形状）、显示态（图表 series）。只有 `DashboardRawData` 与后端直接对应。
3. `cases.enabled` 在后端是 `case_enabled = case_total` 的直接赋值；全仓没有「禁用用例」概念。
4. `system_status` 的三元表达式为 `normal if device_online > 0 or device_total == 0 else no_devices`。
5. 任务统计两份实现：`task_list.api.task_stats(tasks)` 返回 `total/running/pending/success/failed/...`；`dashboard.ai_usage.workflow_task_counts()` 返回 `total/today/running/pending`。前者不含 `today`。
6. drf-spectacular 已在项目中使用（`SPECTACULAR_SETTINGS` 配了 sidecar），新增 serializer 无需新依赖。

## Goals / Non-Goals

**Goals:**

- 统计响应有可机器读取的契约，Swagger 能看到字段与类型。
- 前后端字段集合由一条守护用例绑定。
- 两个不诚实字段（`cases.enabled`、空表 `system_status=normal`）修正。
- 任务统计收敛到一处实现。

**Non-Goals:**

- 不引入前端 codegen（openapi-typescript 之类）与生成物入库。
- 不改响应信封 `{status, data}`、不改路径与鉴权。
- 不改 `ai_usage` / `charts` 的数值口径（只在 `dashboard-read-path` 里改取数方式）。
- 不新增 WebSocket、不改轮询节奏。
- 不动 `/api/cases/stats/`：该端点前端无调用、另有 `enabled=total` / `disabled=0` 的伪字段，但不在本次契约范围内；是否退役另立变更。
- 不动 `/api/tasks/stats/` 里的 `agents: []` 残留字段（同为无消费者数据，另立变更处理）。

## Decisions

1. **用 DRF Serializer 承载契约，而不是 pydantic/dataclass。** 项目已有 drf-spectacular 与 DRF，serializer 能直接喂给 `@extend_schema` 并生成 schema；备选 pydantic 需要额外桥接层。
2. **serializer 不只用于文档，还要被测试拿真实响应校验。** 视图仍返回 dict（不额外付序列化开销），但守护用例用 `DashboardStatsSerializer(instance=payload).data` 与 payload 对比键集合，避免「文档写一套、实现返回另一套」。
3. **前端类型不做 codegen，只做集合级守护。** 引入 codegen 需要新依赖 + 生成物入库 + 构建钩子，收益不抵成本；用 `tests/arch/unit` 读 serializer 字段与 `dashboard.ts` 的类型字段做集合比较，能在字段漂移时立刻红。备选「只靠 code review」被否决：这正是当前失效的机制。
4. **删除 `cases.enabled`，不试图把它算真。** 平台没有「禁用用例」的状态，「已启用数」没有可定义的行为；保留它只会让人以为有。前端读 `total` 即可。
5. **`system_status` 只保留两个取值，修语义而不加状态。** 「设备状态同步失败」当前不可观测，凭空加 `unknown` 会让前端需要处理一个永远不出现的分支。空表返回 `no_devices` 才是事实。
6. **复用 `task_stats` 并给可选 `since`。** dashboard 需要「今日新增」，`task_stats(tasks, since=None)` 的今日数 MUST 与状态桶由**同一条分组查询**产出（`Count("id", filter=Q(created_at__gte=since))`），MUST NOT 另发一次 `count()`：当前统计接口的普通/运营身份分别是 14/15 条 SQL，已顶到 `dashboard-load-performance` 的 15 条预算，多一条即红。`since` 为可选、默认 `None`，既有调用方行为不变；随后删除 `workflow_task_counts`，并把 `ai_usage_stats` 的 `tasks` 改为必填（不再回退）。

## 模块防火墙自检

- 跨 App import：dashboard 调 `task_list.api.task_stats`（api 层，允许），不再自己数；不 import `task_list` 的内部实现。
- 写库：无。
- 前端：不直连数据库；类型收敛只改 `shared/types` 与 composable 映射。
- 契约：信封与 snake_case 不变；字段删除在 proposal 标记 **BREAKING** 并双边同步。

## Risks / Trade-offs

- **[Serializer 与实现漂移]** → 守护用例用真实 payload 校验 serializer 键集合，并在 CI 里跑；serializer 不参与实际响应构造，避免为文档付运行时开销。
- **[给 `task_stats` 加参数可能影响任务清单页]** → `since` 为可选、默认 `None`，行为与现在完全一致；`tests/task` 回归。
- **[今日数与状态桶拆成两条查询会打破 SQL 预算]** → 决策 6 已固定为同一条分组查询内的条件计数；`dashboard-read-path` 的预算守护（普通 ≤14 / 运营 ≤15）是这条约束的执行者。
- **[删除 `cases.enabled` 打断未入库的调用方]** → 全仓 grep（后端、前端、tests、tools、dev_docs）确认无消费者；这是本仓私有接口。
- **[`system_status` 文案变化被当成回归]** → 规格显式写「设备表为空即 `no_devices`」，并在场景里固定页脚文案。
- **[嵌套 serializer 字段多，维护成本高]** → `ai_usage` 与 `charts` 各一个嵌套 serializer，字段清单一次写清；后续字段增减由守护用例提示两侧同步。

## Migration Plan

1. 先加 serializer 与契约守护（不动实现，先让「现状契约」可校验）。
2. 再改两个字段语义（`enabled` 删除、`system_status` 修正）+ 前端同步。
3. 最后收敛任务统计实现并删除 `workflow_task_counts`。
4. 回滚：逐条 revert；无 schema 迁移。
