## Context

现状见 `proposal.md - Why`；行为契约见本变更的 delta specs。以下仅记录实现前必须定下的技术事实：

- 页面入口是 `frontend/src/modules/dashboard/index.vue`（316 行，模板 + 作用域 CSS 在 `DashboardView.style.css`），数据由 `DashboardView.logic.ts` → `composables/useDashboardStats.ts` → `api.ts` 装配。
- 卡片观感的真相源是 `KpiCard.vue` 内部的 `--card-*` 变量与 `shared/styles/cards.css` 的 `.d-card--accent` 三层硬影；`KpiCard` 已在 9 处复用，不能为仪表盘加分支。
- 图表统一走 `shared/composables/useECharts` + `helpers/chartTheme.ts`，现有三个图表组件：`ModelLineChart`（按模型分线，单轴、只画 token）、`TodayUsageChart`（逐小时双轴）、`TrendBarChart`（按日期成功/失败双柱）。
- 报告的手绘序号在 `engines/ae_harness/event/render.py`：`_ORDINAL_GLYPHS`（0–9 手绘 path）、`_ORDINAL_DEFS`（红/蓝渐变 + `feTurbulence` 毛边滤镜）、`_ordinal_svg()`（两位数字、左位 `-2.6°` 右位 `1.8°`、`translate(x 3)`）。前端无对应实现。
- 后端 `apps/dashboard/views.py` 的 `_platform_counts()` **已经**每次都算 `models`（`model_config_api.count_model_configs()`），只是组装 payload 时被 `if operator:` 挡住。

## Goals / Non-Goals

**Goals**

- 页面重排为单列台账，模板与样式一次换掉，不保留旧章节板的分支与开关。
- 复用现有组件承载新内容，能扩 props 的不新建平行组件；被替代的组件直接删文件而不是留作死代码。
- 序号的实现可被其它页面复用（组件自包含，不依赖某个页面的 defs）。

**Non-Goals**

- 不改 `KpiCard` / `AppCard` / `WorkbenchHeader` 组件本体。
- 不做按工作流聚合的后端字段（`charts.workflow_progress`），本变更只落空态。
- 不改统计接口的信封、字段名与既有字段形状（只新增 `models`）。
- 不做暗色模式、不做自定义时间范围。

## Decisions

### 1. 版式：单页重写，不保留旧结构开关

`index.vue` 的 `doc-body` 内改为「指标卡组 + `.ledger`（三行）」，删掉 `.doc-section--board` / `.chapter-head` / `.subhead` / `chip` 全部样式与模板。理由：保留双版式会让 CSS 与模板长期分叉，且评审已确认新版式；回滚靠 git revert 更干净。

替代方案：加 `data-layout="legacy|ledger"` 开关。否决——本项目没有 A/B 需求，多一个分支就是多一处要维护的契约。

### 2. 卡片去阴影与改白底：令牌先行，组件只读令牌

`theme_token_first_workflow` 要求「先定归属、先写令牌、再改消费点」。落法：

1. **模块令牌文件** `shared/styles/tokens/dashboard.css`（selector `.dashboard-workbench`）写表面值：
   ```css
   --app-bg-card: #ffffff;              /* 卡面：白 */
   --comp-card-bg: var(--app-bg-card);  /* 同一元素上重绑别名，见下方注意 */
   --comp-kpi-tilt: 0deg;               /* 指标卡不倾斜 */
   ```
2. **`KpiCard.vue` 改为读卡面令牌**：`--card-bg: var(--comp-card-bg)`（原 `var(--color-lime-97)`），两处「卡底挖孔」的小色块同改。T0 里 `--comp-card-bg` 默认等于 `--app-bg-card`（仍是 `#f7f3e8`），所以全站 9 处复用的视觉不变。
3. **页面 CSS 不再声明任何令牌值**：`box-shadow: none` 这类几何覆盖留在 `DashboardView.style.css`（`.dashboard-workbench :deep(.kpi-card.d-card)`，靠再加一个类压过 `.d-card--accent` 的三层硬影）。

**注意（本次实测踩到）**：`--comp-card-bg: var(--app-bg-card)` 声明在 `:root`，`var()` 在**声明所在元素**上就完成替换，随后以「已替换的值」继承。所以只在 `.dashboard-workbench` 覆盖 `--app-bg-card` **不会**把 `--comp-card-bg` 带过去——卡片仍停留在旧色。必须在模块令牌文件里把 `--comp-card-bg` 一起重绑（同一元素上，它才会取模块自己的 `--app-bg-card`）。浏览器实测：仅覆盖 `--app-bg-card` 得 `rgb(247,243,232)`，同时重绑别名得 `rgb(255,255,255)`。

替代方案：给 `KpiCard` 加 `flat` 变体。否决——需求只有一个页面，加变体等于给 9 处复用引入新分支。

### 3. 序号：新增自包含组件 `OrdinalMark.vue`，从报告移植

组件接收 `value: number`，内部渲染 `<svg class="ord">`，并在**自己这一份 SVG 内**放一份 `<defs>`（渐变 + 滤镜 id 用 `useId()` 生成唯一后缀，`url(#…)` 同步）。理由：仪表盘只有 3 个实例，重复 3 份 defs 的代价可以忽略；换来的是「任何页面直接用都不怕忘记挂 defs」——共用一份全局 defs 一旦漏挂，数字会静默消失。

移植范围：10 条 glyph path、两个 `linearGradient`、`feTurbulence`/`feDisplacementMap` 滤镜参数、`.ord-soft`（8.4 / 0.55）与 `.ord-ink`（5.2）描边。**不移植**报告的 `_CARET` 与 `.caret`（那是折叠触发器）。

替代方案：抽一个全局 `OrdinalDefs.vue` 由页面挂一次。否决理由如上（漏挂即静默失败），且跨页面耦合。

### 4. 图表：扩展 `ModelLineChart`，新增 `CategoryBarChart`

- 周图：给 `ModelLineChart` 加两个可选 props —— `stack?: boolean`（token 序列改为堆叠柱）与 `cost?: number[]`（渲染右轴 + 虚线费用折线）。理由：它已经承载「labels + 按模型 series（tokens/cost）+ 费用单位」这一数据形状与 tooltip 逻辑，新建一份会与它 80% 重复。
- 块 01 用例库柱图：新增 `CategoryBarChart.vue`（单系列分类柱、可点柱、`yFormat` 整数刻度）。理由：`TrendBarChart` 语义是「按日期的成功/失败双柱」，改造成分类柱会让它同时服务两种语义，且它即将随旧执行图一起删除。
- 块 03 首版只渲染空态，不引入任何图表代码。

### 5. 删除而不是留坑

随本变更一起删 `components/TrendBarChart.vue`、`components/TodayUsageChart.vue`、`components/TaskResultPanel.vue`、`components/PartNumber.vue`。理由：它们唯一的消费点都在被替换的页面上；留着就是死代码，且与已归档的 `retire-dashboard-dead-data` 精神相反。

### 6. 后端：`models` 从 `ops` 分支挪到顶层，不改查询

`_build_stats_payload()` 里把 `payload["models"] = {"total": counts["models"]}` 提到 `if operator:` 之外，`ops` 只留 `users`；`serializers.py` 增加顶层 `models`。`_platform_counts()` 已经是每次都算，无新增查询、无新增端点。ETag 由 `_payload_etag(payload)` 对 payload 整体哈希，自动覆盖新字段，不需要额外改缓存键。

替代方案：`ops` 对象对普通用户也返回、但只填 `models`。否决——`ops` 的语义是「运营数据」，让普通用户拿到 `ops` 键会让 `dashboard-stats-contract` 里「普通身份没有 ops」这条契约失效，读代码的人也会误解权限。

### 7. 非运营的模型配置卡为只读

不放开 `/ops/model-configs` 的 `requiresOperator` 守卫。卡片在普通用户下不绑定跳转、不进入可聚焦态、以降低不透明度标注不可用。理由：放宽运营模块的读权限是权限口径变更，需独立评审；而「卡面可见」已经从数据上满足（`models` 全员可拿）。

## Risks / Trade-offs

- [白底卡片 + 无阴影后，浅色模块色（`--c-runner` 桃粉、`--c-workflow` 天蓝）在白底上边界偏弱] → 描边按模块色 42% 混卡色；若肉眼发虚，提到 55%，并保留 2.5px 宽度（细则在 tasks 的验收项里）。
- [每实例 `feTurbulence` 滤镜有渲染开销，弱机可能掉帧] → 只有 3 个实例且尺寸 30px；若窄屏掉帧，降级为纯色描边数字（保留 `aria-label`）。
- [删除 4 个组件后有 import 残留或测试引用] → tasks 里把 `npm run typecheck` 与 dashboard 相关单测作为该步的验收条件。
- [`models` 进顶层后，契约校验测试与前端 `DashboardRawData` 类型必须同步] → 两边同一次提交内改，靠 `dashboard-stats-contract` 的机器校验兜底。
- [块 03 首版空态如果没人跟进，会长期停留在空态] → proposal 已把按工作流聚合列为独立后端变更；tasks 里留一条「空态文案显式指出所缺字段」，让缺口在界面上可见。

## Migration Plan

1. 后端先改（字段新增，向后兼容）：加 `models`、`ops` 去掉 `models`、serializer 与契约测试同步。
2. 前端随后换页（依赖新字段；旧字段 `ops.models` 不再被读）。
3. 无数据迁移、无表结构变更、无灰度开关需求：仪表盘是只读页，直接替换。
4. 回滚：`git revert` 前端与后端两个提交即可；后端字段是新增，旧前端忽略它不会报错，所以可以只回滚前端。

## Open Questions

无。块 03 空态文案、翻页阈值、序号降级策略都已在本文件与 specs 中定死。
