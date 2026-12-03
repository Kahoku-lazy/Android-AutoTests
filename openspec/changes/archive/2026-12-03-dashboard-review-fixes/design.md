## Context

动机与范围见 `proposal.md`。当前事实（均为实测）：

- 三处 ECharts tooltip 用字符串 formatter，ECharts 默认 `renderMode: "html"`，字符串经 innerHTML 注入；`frontend/src` 内没有任何 HTML 转义工具。
- `--app-value-number` 为纯青 `#4ecdc4`，对白底按 WCAG 相对亮度算得对比度 ≈ 1.9:1；`dashboard-ai-usage`（由 `dashboard-visual-board` 新增、未归档）要求 ≥ 4.5:1。
- `useECharts` 用 `ref(null)` 存实例，Vue 会深度代理 ECharts 内部对象图；`CategoryBarChart` 又通过该 ref 做 `off/on("click")`。
- `useDashboardStats._fetchAndMap` 的变更签名不含 `workflowProgress`，静默刷新在其它字段未变时提前 `return`。
- 后端 `ai_usage.py` 的工作流聚合仅按 `-done` 排序，同值顺序不稳定，进而使 `_payload_etag` 抖动。
- 活动历史弹窗只渲染 `action / time / detail`，而后端已把任务状态改为结构化 `status`，`detail` 不再承载状态。

## Goals / Non-Goals

**Goals:**

- 一处转义工具覆盖三个 tooltip，行为由单测钉住。
- 数值单位与配色各自只有一处定义（格式化函数、令牌各一个）。
- 图表实例不再被响应式代理；静默刷新的判定包含新图所需数据。
- 图表刻度、标签、柱顶留白、可访问名称在任何数据下都成立。
- 用例项目详情有键盘路径，且不依赖画布点击。
- 死代码与补测缺口一次清干净。

**Non-Goals:**

- 不改后端响应字段形状，不加周偏移参数，不改 `/ops/model-configs` 的运营守卫。
- 不重做台账版式，不引入新的图表库或主题系统。
- 不改静默刷新周期（`DASHBOARD_REFRESH_MS`）与 ETag 协议本身。

## Decisions

### 1. 转义工具放 `shared/helpers/html.ts`

`escapeHtml(value: unknown): string`，转义 `& < > " '` 五个字符，空值转空串。放在 shared/helpers 而非 `chartTheme.ts`：它不是图表主题，活动流、后续任何 innerHTML 场景都要用；图表层只负责调用。

备选：把 formatter 改成 `renderMode: "richText"`。否决——富文本模式会丢掉 tooltip 里的 `<b>` 强调与分色，且三张图的 tooltip 结构要重写。

### 2. 数值色用 `color-mix` 混出青墨深色

`--app-value-number: color-mix(in srgb, var(--color-teal-49) 45%, var(--ink))`，按 WCAG 公式算得 ≈ 6:1。选它而不是纯墨：保留模块的青色识别度，同时高于 4.5:1 门槛；选它而不是改 `--color-teal-49`：后者被全站多处消费，改令牌会外溢。

备选：直接用 `var(--ink)`。否决——数值与字段名同色，层次消失。

### 3. 数值单位收敛到 `tokenParts`

`tokenParts` 升级为唯一换算入口（≥1e9 → B，≥1e6 → M，≥1e3 → K，其余原值），`dayParts` 删除，`toMillions` 随之删除（`UseDashboardStatsReturn`/`logic` 里不再需要）。今日值与累计值都用 `tokenParts`。

备选：保留 M 档、加 `toFixed(4)` 兜底。否决——会出现 `0.0052M` 这类更差的可读性。

### 4. 图表实例 `shallowRef` + `markRaw`

声明改 `shallowRef(null)`，赋值改 `chart.value = markRaw(instance)`。`CategoryBarChart` 的 `watch(chart, …)` 语义不变（仍在新实例时重挂点击），但拿到的就是原始实例。

备选：只加 `markRaw`。否决——`ref` 的 `.value` 赋值仍会对新对象做深层响应式包装，除非同时改 `shallowRef`。

### 5. 图表轴配置上提到 `chartTheme.ts`

新增 `chartCategoryAxis(labels, extra)` / `chartCountAxis()`：分类轴统一 `interval: 0`、`width: 96`、`overflow: "truncate"`、字号 20；计数轴统一 `minInterval: 1`、`splitLine`、字号 18 且不再手写 `Math.round`。两张柱状图各自只覆盖 `grid`（顶部留白 32 / 底部图例 56）与数据。

备选：各图各写一份。否决——本次评审已经证明两份会各自漂移。

### 6. 无障碍：容器命名 + 图下链接行

图表容器加 `role="img"` + `aria-label`（概括数据范围，不放全量数据）。用例项目详情改为在图下渲染一行紧凑的 `<RouterLink>`（引用 `caseProjectCards` 的 `path`），空态把提示文字换成指向 `/cases` 的链接。选可见链接而不是 `sr-only`：视觉隐藏的焦点框等于没有焦点，键盘用户会迷失。

备选：给 ECharts 开 `aria.enabled`。否决——ECharts 自身 aria 只覆盖图表内部语义，平台路由跳转仍需真实链接。

### 7. 历史弹窗抽取状态徽标小组件

把看板条目里的状态徽标抽成 `components/ActivityStatusPill.vue`（单 `span` + 样式），看板与历史行共用，避免两处 class 与配色漂移。

### 8. `OrdinalMark` 三处几何修复

画布改 `viewBox="-2 -2 58 42"`（原 50×36 会把第二位数字右缘裁掉）；滤镜改 `filterUnits="userSpaceOnUse"` 并给显式区域 `x=-6 y=-6 width=36 height=42`（默认 `objectBoundingBox` 对「1」这种窄字形只留 3.85 单位 padding，不足 5.5）；蓝色渐变改到字形局部空间 `x1=4 x2=24`；`aria-label` 用 `ordinalNumber(value)` 归一值。

备选：只把滤镜区放大到 170%（第一版做法）。否决——实测证明裁剪发生在 SVG 根而非滤镜，且百分比区域对窄字形仍然不够，已换成用户坐标区域。

### 9. 后端排序补次级键

`.order_by("-done", "-running", "workflow_id")`，稳定 top-6 与 ETag。

### 10. 清理与版本号

删除 `todayUsageChart` 等 6 个无人消费的 ref（连同接口/默认值/映射/赋值/单测断言）、`ops.models`、`CaseProjectCardDisplay.color/projectId` 与 `PROJECT_CARD_COLORS`、`.chart-panel--pending`、`.tape-card__act`；`index.vue` 把 `v-for` 从 `v-else` 上拆到内层 `<template>`，删掉 `casesPage` 的 reset watcher 保留 clamp；`package.json` 的 `vue` 提到 `^3.5.0`（`useId` 的版本前提）。

## 模块防火墙自检

- 跨 App import：无新增。后端只改 `backend/apps/dashboard/ai_usage.py` 内部排序，不动 App 边界。
- 跨 App 依赖 service/runner：无。
- INSERT/UPDATE/DELETE：本变更不含写操作，仪表盘仍是只读数据面。
- 前端不直连数据库：不涉及。
- 新增跨模块依赖：`shared/helpers/html.ts` 被 `modules/dashboard/**` 引用，方向是「模块 → shared」，符合现有依赖方向。

## Risks / Trade-offs

- [删 6 个统计 ref 会打掉 `useDashboardStats.spec.ts` 的断言] → 同步改测试；后端字段保留，回滚只需恢复前端读取。
- [`dashboard-visual-board` 未归档时，本变更的 ai-usage 口径写在其增量里] → 归档顺序必须是视觉板先、本变更后；已在 proposal 注明，归档时按此顺序。
- [图下链接行会改变台账版式的高度] → 链接行与图例同字号、行高压缩到 20px，视觉上并入图表区；需在浏览器复核一屏高度。
- [`color-mix` 的浏览器支持] → 项目已在 `ActivityTimeline` 使用 `color-mix`，沿用同一前提。
- [把 `vue` 声明提到 `^3.5.0` 可能影响其它依赖的 peer 范围] → 先只改声明，`npm install` 后跑全量前端单测与构建；若 peer 冲突则回退该条，`useId` 改用 `crypto.randomUUID()` 兜底。

## Migration Plan

按波次提交，每波可独立回滚：① 转义工具 + 令牌；② `useECharts` + 刷新签名；③ 图表 helper 与组件（含 a11y）；④ 页面与历史弹窗；⑤ 死代码清理与补测；⑥ 后端排序。回滚策略为 `git revert` 对应提交；无数据迁移、无接口兼容问题。
