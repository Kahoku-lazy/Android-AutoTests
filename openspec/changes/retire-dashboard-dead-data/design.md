## Context

见 proposal.md - Why。补充三条方案必需的事实：

1. `GET /api/dashboard/stats/` 当前返回 13 个顶层字段（含运营 `ops`），其中 `usage_ledger`、`ai_usage.by_role`、`ai_usage.agents`、`ai_usage.archived_hourly_cost`、`charts.ai_tokens.voice_by_model` 在前端只有映射、没有渲染点（[useDashboardStats.ts](frontend/src/modules/dashboard/composables/useDashboardStats.ts) 写入 ref 后无人读取）。`recent_activities` 是例外：它被首屏「最近动态」消费，本变更保留。
2. `usage_ledger.api.usage_dashboard()` 与 `usage_summary()` 在全仓没有其它调用方；`_agg_by_role()` / `_agent_usage()` 直接返回 `{}` / `[]`。
3. `dashboard-ai-usage` 仍要求「五张 KPI 卡」与「Voice 来源 Token 消耗」，与当前实现（单张平台账单卡、图内已无 Voice 数据）不一致；`model-usage-ledger` 仍要求 Voice 图表。

## Goals / Non-Goals

**Goals:**

- 从统计响应中删掉 4 组无消费者字段，并让规格与实现重新一致。
- 删掉后端死脚手架与 `usage_ledger` 的仪表盘专用聚合路径。
- 删掉前端对应的死 UI、死类型、死样式，且页面可见行为（除 Voice 切换消失外）零变化。

**Non-Goals:**

- 不做读路径优化（查询预算、索引、缓存属于 `dashboard-read-path`）；删死链带来的 5 条查询减少是副产品，不作为本变更的目标。
- 不删除 `ai_usage_records` 表、不清理历史 Voice 数据、不改 `ModelUsage` 模型。
- 不统一响应契约与字段类型（属于 `unify-dashboard-contract`）。
- 不调整任务与用例的作用域口径。

## Decisions

1. **直接删字段，不做 deprecated 过渡。** 唯一消费者是本仓前端，同一变更内同步改完；保留 deprecated 字段等于继续为每轮轮询付 5 条聚合。备选「先标记再删」需要两轮发布，收益为零。
2. **`usage_summary()` 与 `usage_dashboard()` 一起删。** 二者全仓无其它调用方，且 `usage_dashboard` 并没有复用 `usage_summary`（而是直接调 `_shape_summary`），保留任何一个都会留下「看着像公共 API、其实没人用」的坑。备选「保留 `usage_summary` 作为公共能力」被否决：没有消费者的公共 API 只是债。
3. **前端删除顺序：先删 UI 引用，再删类型与默认值。** 让 `vue-tsc` 直接把残留引用报出来，避免「类型留着、模板删了」的半删除状态。
4. **规格回归用 MODIFIED，能力退役用 REMOVED。** 「五张 KPI 卡」是同一能力的行为描述过期，改成当前实现（MODIFIED）；Voice 图表与来源过滤是整条能力退役（REMOVED + Reason/Migration），不写成「仍然存在但不渲染」。
5. **测试改断言方向：从「字段为空」改成「字段不存在」。** 现有 `assert stats["agents"] == []` 会阻止这次删除，必须一起改，否则测试在保护死代码。

## 模块防火墙自检

- 跨 App import：本变更只删 `dashboard` 与 `usage_ledger` 内部的代码与调用，不新增任何跨 App import；`dashboard` 继续按只读方式使用其它 App 的 Model 与 `api.py`。
- 写库：无 INSERT / UPDATE / DELETE；`backend/apps/usage_ledger/api.py` 的写路径（`record_usage` 等）不动。
- 前端：不直连数据库，仪表盘不做写操作；删除的是模块内 UI、类型与样式。
- 规格同步：4 个能力按 delta 更新，均带场景；`REMOVED` 条目均写 Reason + Migration。

## Risks / Trade-offs

- **[外部脚本或未入库的调用方仍读 `usage_ledger`]** → 全仓 grep（后端、前端、tests、tools、dev_docs）确认无消费者；这是本仓私有接口，外部集成不在本仓范围内，如需保留应由需求方提出。
- **[删除 `usage_summary` 后未来要按来源汇总得重写]** → Migration 已写明重建口径（单一聚合入口 + 真实消费者），且 git 历史保留原实现。
- **[前端删块残留死 CSS / 死类型]** → 用 `vue-tsc` + 死类名 grep（`agent-usage-list`、`timeline-item--agent`、`voiceByModel`）双重校验，并在视觉自检里确认章节高度未塌。
- **[与 `dashboard-read-path` / `unify-dashboard-contract` 改同一份响应契约]** → 归档顺序固定为 本变更 → `dashboard-read-path` → `unify-dashboard-contract`；后两者的 delta 以后置状态为前提编写。
- **[Voice 切换消失被误判为功能回退]** → proposal 与规格里写明 Voice 链路已下线、`source=voice` 无写入方；如需恢复语音统计，按新来源重新立项。

## Migration Plan

1. 后端先删响应字段与死函数（前端此时会多映射 `undefined`，但默认值兜底，页面不白屏）。
2. 前端同变更内删映射与 UI，收尾后再跑全链门禁。
3. 回滚：`git revert` 单个提交即可，无数据迁移、无 schema 变更。
