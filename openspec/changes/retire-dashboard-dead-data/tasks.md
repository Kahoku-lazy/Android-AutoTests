## 1. 后端收缩响应与删死函数

- [x] 1.1 `backend/apps/dashboard/views.py` 删除 `usage_dashboard` 的 import 与 `payload["usage_ledger"]` 赋值；验证：`python manage.py check` 0 issues，`ruff check backend/apps/dashboard` 通过。
- [x] 1.2 `backend/apps/dashboard/ai_usage.py` 删除 `_agg_by_role`、`_agent_usage`、`_archived_hourly_cost`、三个函数上的 `agents` 形参与 `del agents`、`hourly = ledger` 别名、`ai_usage` 中的 `by_role` / `agents` / `archived_hourly_cost` 键、`ai_daily_series` 的 `voice_by_model` 分支与 `_daily_rows` 的 `source` 形参；验证：`python -m pytest -c tests/pytest.ini tests/dashboard -m "unit or integration"` 通过（断言随 1.5 修改）。
- [x] 1.3 `backend/apps/usage_ledger/api.py` 删除 `usage_dashboard()`、`usage_summary()` 及仅供二者使用的私有辅助（`_period_start`、`_scoped_usage`、`_grouped_rows`、`_shape_summary`、`_recent_records`、`_record_payload`、`_provider_label`，删除前逐个确认无其它引用）；验证：`grep -R "usage_summary\|usage_dashboard\|_shape_summary" backend/ tests/ utils/ tools/` 只命中本变更的删除记录，`ruff check backend/apps/usage_ledger` 通过。
- [x] 1.4 `tests/dashboard/api/test_dashboard_agent_usage.py` 把 `assert stats["agents"] == []` 改为断言键不存在（`"agents" not in stats`、`"by_role" not in stats`）；验证：该用例通过，且新增一条「响应不含 usage_ledger」的断言。

## 2. 前端删死链

- [x] 2.1 `shared/types/dashboard.ts` 删除 `UsageLedger`、`UsageSummary`、`UsageRecord`、`UsageCategory`、`UsageProvider`、`UsageMetric`、`DashboardUsageLedgerRaw`、`ByRoleMetric`、`RoleTokenUsage`、`AgentUsage`，以及 `DashboardStats` / `DashboardRawData` / `AiUsage` 中的对应字段（含 `archivedHourlyCost`）；验证：`npm run typecheck` 报出的残留引用全部在 2.2 内修完。
- [x] 2.2 `composables/useDashboardStats.ts` 删除 `DEFAULT_USAGE_LEDGER`、`emptyUsageSummary`、`DEFAULT_AI_USAGE.byRole` / `agents` / `archivedHourlyCost`、`mapStatsResponse` 中的 `usageLedger` / `byRole` / `agents` / `archivedHourlyCost` / `voiceByModel` 映射，以及页面未消费的 `deepseekCostChart` ref 与映射；验证：`npm run typecheck` 通过。
- [x] 2.3 `modules/dashboard/index.vue` 删除智能体用量卡整块（`stats.aiUsage.agents.length` 分支与 `.agent-usage-list`）、「全部 / Voice」切换与 `trendScope`、未使用的 `deepseekCostChart` 解构；`DashboardView.logic.ts` 删除 `tokenSeries` / `costSeries` 与 `voiceByModel` 依赖；验证：`npm run typecheck` + `npm run test` 通过，页面上不存在 Voice 控件。
- [x] 2.4 `DashboardView.style.css` 与 `index.vue` 内联样式删除 `.agent-usage-list`、`.agent-usage-card`、`.trend-scope` 及仅服务智能体卡/切换的规则；验证：`npm run lint:styles` 通过，`grep -R "agent-usage\|trend-scope" frontend/src` 0 命中。
- [x] 2.5 `components/TaskResultPanel.vue` 删除 `task.cases`、`task.total`、`task.passed`、`task.failed` 渲染分支与 `statusMeta.partial`；`components/ActivityTimeline.vue` 删除无人引用的 `defineExpose` 与 `.timeline-item--agent` 样式；验证：`npm run typecheck` 通过，两个组件的单测通过。

## 3. 测试与契约守护

- [x] 3.1 更新 `frontend/tests/dashboard/**`：删除 Voice / agents / usageLedger 相关断言，补一条「渲染层不含 Voice 切换」的用例；验证：`npm run test` 全绿。
- [x] 3.2 检查 `tests/arch/unit` 中与仪表盘响应形状相关的守护用例，若有字段清单则同步收缩；验证：`python -m pytest -c tests/pytest.ini tests/arch -m unit` 通过。

## 4. 规格与门禁

- [x] 4.1 归档前核对 4 个 delta 与实现的对应关系（Voice 图表消失、账单卡层级、字段清单、`usage_summary` 删除）；验证：`openspec validate retire-dashboard-dead-data --strict` 通过。
- [x] 4.2 跑后端门禁；验证：`python manage.py check` + `ruff check backend/apps/dashboard backend/apps/usage_ledger` + `python -m pytest -c tests/pytest.ini -m "unit or integration"` 通过。
- [x] 4.3 跑前端门禁；验证：`npm run typecheck` + `npm run build` + `npm run test` + `npm run lint:styles` 通过。
- [x] 4.4 人工视觉自检：打开 `/dashboard`，确认三章节高度未塌、账单卡与两张趋势图正常、无 Voice 控件、无智能体卡；验证：截图对比变更前后（1440×900）。
