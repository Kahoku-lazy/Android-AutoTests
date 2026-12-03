## Why

仪表盘当前的「三块章节板 + 板内再堆卡片」结构一屏里堆了 3 个章节头、3 层硬影与 5 张带阴影的指标卡，扫读成本高、视觉重心散。需求方给出「左标签台账」版式草图，要求据此把页面重排成一块可视化看板。

## What Changes

- **页面版式**：三个章节钉板 → 单列台账。第一行通栏 5 张扁平指标卡，其下三行「左侧窄标签 + 右侧主视图」，行标签带 `01 / 02 / 03` 手绘序号。
- **页头**：`WorkbenchHeader` 只留图标砖与「仪表盘」标题，副标题那一行整行移除。
- **页脚**：底部「最近更新: … ｜ 系统状态: …」整块移除；接口字段保留、前端不再消费。
- **指标卡**：保留 `KpiCard` entry 卡形（图标砖 + 卡标题 + 42px 大数字 + 图钉），但**去掉硬阴影、去掉微倾**，卡底改为纯白。
- **第 5 张卡**：由「任务数量」换成「模型配置」；模型配置计数改为对所有登录用户返回。非运营只是卡面可见、不可点进（`/ops/model-configs` 的运营守卫不放宽）。
- **行 01 平台测试用例数量**：用例项目入口卡 → 用例库柱状图（X＝用例库名称，Y＝用例数量）；逾 6 个按页翻，标题右侧显示「共 N 条」。
- **行 02 AI 用量**：单张「平台账单」卡 → 5 张工作流卡形小卡（总用量 / 总费用 / 输入 Token / 输出 Token / 平均缓存命中率）；两张图（近 7 日 + 今日）→ **只留一张**近 7 天周图；翻周按钮恒置灰。
- **行 03 助手概览**：按日期聚合的执行图 → 按工作流聚合的柱状图（图例＝已完成 / 进行中），并新增 `charts.workflow_progress` 聚合字段；任务执行结果面板移除；最近动态并入本行图下。
- **区块序号**：复用测试报告的 SVG 描边数字（左位红、右位蓝、湍流毛边），新增前端组件承载；不带报告里那个折叠 `▸`。
- **BREAKING**：`dashboard-chapter-boards` 能力整体退役，由新的 `dashboard-visual-board` 承接页级版式约束。

## 关联文档

无可引用的 PRD 编号：本次改版由需求方直接给出线框草图与逐条口头意见（页头去副标题、页脚移除、卡片纯白、序号样式等），无需求编号可挂。设计依据见原型 `temps/dashboard-kanban-proto.html`（含布局改法、数据口径与去重结论三节）。

## Capabilities

### New Capabilities

- `dashboard-visual-board`: 仪表盘页级版式——单列台账的三行结构、通栏指标卡组、行标签与区块序号、卡片白底无阴影、页头与页脚的取舍、行内主视图的排布与首版空态。

### Modified Capabilities

- `dashboard-chapter-boards`: 七条需求整体移除（三章节钉板、章节头层级、章节头 chip、章节外壳实线、运营配置子组、任务数量卡、只读数据面）。页级版式由 `dashboard-visual-board` 重新定义。
- `dashboard-ai-usage`: 「平台账单卡」改为五张小卡；「AI 用量区块承载用量趋势图」由两张图收缩为一张近 7 天周图；数值配色口径随小卡改写。
- `dashboard-trend-charts`: 「今日用量折线图按时间进度绘制」移除；按日图表由三张收缩为两张（用例库图 + 按工作流的比例图），横轴口径随主视图调整。
- `dashboard-agent-tasks`: 执行图由按日期聚合改为按工作流聚合，首版给空态；「任务执行结果面板」移除。
- `dashboard-activity-timeline`: 首屏最近动态由独立章节移入「助手概览」行图下，条数与他人口径不变。
- `dashboard-case-project-cards`: 用例项目 KPI 入口卡改为用例库柱状图，项目集合同步与空态约束保留。
- `dashboard-ops-overview`: 模型配置计数改为对所有登录用户返回；「运营配置」子区与用户管理卡移除。
- `dashboard-stats-contract`: 统计响应顶层新增模型配置计数字段；`ops` 仍只对运营返回，且不再承载模型数。

## Impact

- 前端：`frontend/src/modules/dashboard/`（`index.vue`、`DashboardView.style.css`、`components/*` 中的 `TrendBarChart` / `ModelLineChart` / `TodayUsageChart` / `TaskResultPanel` 增删改）、新增序号组件（`shared/components/` 下）。`WorkbenchHeader` 与 `KpiCard` 组件本体不改，只改调用与作用域覆盖。
- 后端：`backend/apps/dashboard/views.py` 的 `_build_stats_payload` 与 `serializers.py`（模型计数移出 `operator` 分支）；不新增端点。
- 契约：统计响应顶层新增一个字段，其余字段形状不变；`chart.ai_tokens` 仍需 7 天窗口，不加周偏移参数。
- 测试：前端 dashboard 单测与统计契约测试需同步；后端 `apps/dashboard` 相关单测补模型计数用例。
