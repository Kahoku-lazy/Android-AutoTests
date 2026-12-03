## Why

`dashboard-visual-board` 重排上线前做的两次代码评审（全仓 32 条 + 仪表盘模块 20 条，去重 30 个问题）暴露了 5 类必须修的问题：三处图表 tooltip 存在存储型 XSS、白底数值对比度 1.9:1 低于规格要求的 4.5:1、ECharts 实例被 Vue 深层响应式包裹、静默刷新不同步工作流进度图、活动历史弹窗丢失任务状态。这些问题不修就带着安全漏洞与规格违约上线。

## What Changes

- **XSS 收口**：新增共享 `escapeHtml`，三处 ECharts tooltip（用例库柱状图、工作流进度图、模型用量图）只对动态字符串转义，数字不转义。
- **数值色与单位口径**：`--app-value-number` 由纯青改为「45% 青 + 55% 墨」的混色（实测对比度约 6:1，满足 ≥4.5:1）；AI 用量小卡的「今日值」与「累计值」统一到 K/M/B 紧凑单位，不再出现「今日：0.00M」。
- **实例与刷新**：`useECharts` 改用 `shallowRef` + `markRaw` 保存 ECharts 实例；`useDashboardStats` 的变更签名补 `workflowProgress`，静默刷新能同步工作流进度图。
- **图表可读性**：两张柱状图的计数轴改整数刻度（`minInterval: 1`）、分类标签加宽截断、柱状图顶部留白，避免重复刻度、标签压字与柱顶数字被裁。
- **无障碍**：两张图容器补可访问名称；用例项目的详情入口恢复键盘可达路径。
- **历史弹窗**：活动历史行与看板一致显示任务状态徽标。
- **后端排序稳定**：工作流聚合排序补 `running` 与 `workflow_id` 次级键，消除 top-6 抖动与 ETag 不稳定。
- **清理与补测**：删除 6 个无人消费的统计状态、`ops.models`、项目色死字段、2 条死 CSS；补齐映射、转义、状态徽标、`stack + cost` 分支的单测。
- 非破坏性：统计接口字段形状不变，后端只改排序键；显示口径变化仅限仪表盘页内数值格式化。

## 关联文档

无关联 PRD 编号：本次修复直接来自两份代码评审输出与 `dashboard-visual-board` 变更的验收结论，无需求编号可挂。

## Capabilities

### New Capabilities

- `dashboard-chart-rendering`: 仪表盘图表的渲染约定——tooltip 文本按字面呈现（不当 HTML 解释）、计数轴整数刻度、分类标签不重叠且全名可获取、图表可被读屏识别且用例项目可键盘进入。

### Modified Capabilities

- `dashboard-activity-timeline`: 活动历史弹窗必须与看板条目同样呈现任务状态。
- `dashboard-agent-tasks`: 按工作流聚合的执行图必须在数据变化后的一个静默刷新周期内更新。

> 数值单位（K / M / B）与数值色（青墨混色）两处口径变化，直接改在 `dashboard-visual-board` 的 `dashboard-ai-usage` 增量里：那两个需求由该变更新增、尚未归档，主 spec 里还不存在同名需求，任何其它变更对它提 MODIFIED 都会被归档阶段拒绝（已实测）。代码侧仍由本变更实现。

## Impact

- 前端：`frontend/src/modules/dashboard/`（`index.vue`、`helpers/categoryBar.ts`、`helpers/workflowProgress.ts`、`helpers/chartTheme.ts`、`components/ModelLineChart.vue`、`components/CategoryBarChart.vue`、`components/WorkflowProgressChart.vue`、`components/ActivityTimeline.vue`、`composables/useDashboardStats.ts`、`DashboardView.logic.ts`、`DashboardView.style.css`）
- 前端共享层：新增 `shared/helpers/html.ts`；改 `shared/composables/useECharts.ts`、`shared/components/OrdinalMark.vue`、`shared/components/KpiCard.vue`、`shared/styles/tokens/dashboard.css`、`shared/types/dashboard.ts`、`frontend/package.json`
- 后端：`backend/apps/dashboard/ai_usage.py` 排序键
- 测试：`frontend/tests/dashboard/**`、`frontend/tests/shared/**`，新增转义与图表契约用例
