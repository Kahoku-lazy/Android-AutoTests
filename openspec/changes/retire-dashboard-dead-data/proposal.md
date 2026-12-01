## Why

仪表盘统计接口里长期挂着三块没有任何消费者的数据：`usage_ledger` 整块（每次请求 5 条聚合 + 20 条明细）、`ai_usage.by_role` / `ai_usage.agents`（后端恒为 `{}` / `[]`）、以及 `charts.ai_tokens.voice_by_model` 与前端「Voice」切换（`source=voice` 已无任何写入方）。这些字段不是免费的：它们让每次统计请求多打 5 条 SQL、让前端多映射 3 组默认值、让规格与实现互相指认——`model-usage-ledger` 仍要求「Voice 用量图表」，而 Voice 链路在 `voice-workflow-exit` 之后已经下线。

## What Changes

- **BREAKING**：`GET /api/dashboard/stats/` 响应删除 `usage_ledger`（today / total / voice_today / voice_total / recent）。
- **BREAKING**：`ai_usage` 删除 `by_role`、`agents` 与 `archived_hourly_cost`；`charts.ai_tokens` 删除 `voice_by_model`。
- 保持不变：`recent_activities` 是首屏最近动态的数据来源（`2026-11-30` 起由统计接口一并返回），本变更 MUST 保留该字段与其前端渲染。
- **BREAKING**：`backend/apps/usage_ledger/api.py` 删除 `usage_dashboard()` 与 `usage_summary()`（全仓无其它调用方），及其仅供二者使用的私有辅助。
- 删除 `ai_usage.py` 里的死脚手架：`_agg_by_role()`、`_agent_usage()`、`agents` 形参、`hourly = ledger` 别名。
- 前端删除：智能体用量卡整块、`.agent-usage-list` 样式、Voice 切换、`usageLedger` 默认值与映射、`deepseekCostChart` 映射与 `tokenSeries` / `costSeries`（页面未消费）、`TaskResultPanel` 中后端从不返回的 `cases` / `passed` / `failed` / `total` 分支与 `partial` 状态、`ActivityTimeline` 未被引用的 `defineExpose`。
- 规格回归：`dashboard-ai-usage` 里仍要求「五张 KPI 卡」的过期要求，改为当前实现的「单张平台账单卡」；同时删除「Voice 来源 Token 消耗」图表要求。
- 测试清理：`tests/dashboard/api/test_dashboard_agent_usage.py` 用 `assert stats["agents"] == []` 锁死了死字段，随字段一起改。

## 关联文档

PRD-平台总需求（仪表盘口径与章节构成）。本变更只做删除与规格回归，不新增需求；同批清理清单见 `openspec/cancelled/retire-backend-dead-code/tasks.md` §7.2（该变更已取消，由本变更承接其中的仪表盘部分）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `dashboard-ai-usage`: 删除 Voice 图表要求；「五张 KPI 卡」要求回归为「单张平台账单卡」
- `dashboard-chapter-boards`: 章节虚线壳要求里移除「智能体用量卡」
- `dashboard-load-performance`: 移除「只读一次智能体」与「用量汇总单次聚合」两条要求，新增固定的响应字段清单
- `model-usage-ledger`: 移除「Voice 用量图表」与「用量来源过滤」两条要求

## Impact

- 后端：`backend/apps/dashboard/{views.py,ai_usage.py}`、`backend/apps/usage_ledger/api.py`
- 前端：`modules/dashboard/{index.vue,DashboardView.logic.ts,DashboardView.style.css}`、`composables/useDashboardStats.ts`、`components/{TaskResultPanel,ActivityTimeline}.vue`、`shared/types/dashboard.ts`
- 接口：`/api/dashboard/stats/` 字段收缩（**BREAKING**），路径与鉴权不变
- 测试：`tests/dashboard/api/**`、`frontend/tests/dashboard/**`、`tests/arch/unit` 中的响应形状守护
