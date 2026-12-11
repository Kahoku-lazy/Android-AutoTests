## Context

报告文档 `*.report.json` 有两条产出路径，都在 `engines/ae_harness/event/report_model.py`：

- `build_aligned_report()`：平台 SOP 走这条，输入是 `.aligned.json` 里的事件流；`_aligned_spans()` 用事件 `created_at` 差值生成 `spans[]`（`round` / `step` / `start_ms` / `end_ms`）。
- `build_run_report()`：引擎直跑走这条，输入是 `RunRecord`；`spans[]` 用 `perf_counter` 相对毫秒，`steps[].span_ms` 已有值。

aligned 路径的 `_aligned_steps()` 把 `span_ms` 硬编码成 `0.0`，所以报告页工具卡的耗时一直是空的；`phases[]` 只有 `count` / `roles`。

前端 `viewer/index.vue` 从 `document/?part=report` 取 `phases` / `steps`，只渲染 `count` / `roles`；页面样式是全局导入的 `viewer/index.style.css`，而 KPI 卡片标签字号来自共享 `KpiCard` 的 scoped 样式（`--app-size-md` = 16px），全局规则会被 scoped 规则压过。

`modules/dashboard/helpers/valueParts.ts` 已有 `tokenParts()`（`999,950 → M`、`999,995,000 → B`），报告页却用 `toLocaleString()` 显示原始数字。

约束：报告页页身字号三档、KPI 卡片字体是唯一例外；前端令牌先行、不新增字面量；`engines/**` 全仓不写注释；跨模块共享实现只能放 `shared/`。

## Goals / Non-Goals

**Goals:**

- 子目标级「模型时间 / 工具时间」与工具卡单次耗时，只在一处（引擎落盘）算一次，报告文档自描述。
- 六张 KPI 卡片符合新口径：标签 20px、第六张为「词元」+ K/M/B。
- 页签顺序、默认页、底部调用数口径正确。
- 退役已无入口的 trace 面板，并同步退役对应规格条款。

**Non-Goals:**

- 不改 `?part=trace` 接口、不删事件日志、不改报告路由与响应信封。
- 不改共享 `KpiCard` 的 props 与行为（另外 5 个消费方零变化）。
- 不改 dashboard 的「Token」文案与 K/M/B 行为（只搬实现位置）。
- 不做报告删除 / 清空（另开变更单）。

## Decisions

### D1 聚合放在引擎落盘，而不是后端读取时或前端

- 备选 A（后端 `document_part` 读取时聚合）：能覆盖旧报告，但把派生逻辑塞进只读投影层，且 `round → 子目标` 的归属要在后端再实现一套；用户已确认「旧报告不需要」。
- 备选 B（前端用 `trace` 分段算）：要多拉一次分段，且违反「页面上不出现页面侧估算的数字」。
- 选择：`build_aligned_report()` 与 `build_run_report()` 都调用新增的纯函数 `event/phase_time.py::annotate(phases, steps, spans)`，报告文档直接带结果。
- 归属规则：工具 span 按 `step` → 子目标；模型 span 按 `round` → 同 round 内首个工具 span 的 `step` → 子目标。`round` 是「一次模型调用及其产出的调用集合」，粒度比 reply 更细，跨子目标时只影响极小概率。
- 边界：一个 round 的调用跨两个子目标时全部计入先出现的那个；没有工具调用的模型轮次（如最后一段总结）不计入任何子目标；两类耗时相加小于总耗时，差额是非调用开销，不摊派。

### D2 `steps[].span_ms` 只在原值为 0 时回填

run 路径已有正确值，不能被覆盖；aligned 路径由对应工具 span 回填。

### D3 KPI 标签 20px 用页面作用域覆盖，不改共享组件

- 选择器 `.report-workbench .kpi-row .kpi-card--kpi .kpi-card__label`：比 `KpiCard` 的 `.kpi-card--kpi .kpi-card__label[data-v-*]` 多一层，稳定压过。
- 备选：给 `KpiCard` 加 `labelSize` prop —— 扩了共享组件契约与规格，收益不足；仓库既有先例是 `TaskStatsStrip` 的 `:deep()` 覆盖。

### D4 结论 PASS / FAIL + 原文备注

值取 `meta.ok` 映射 `PASS` / `FAIL`；卡片默认插槽放一行 14px 次要色备注，内容是后端 `meta.verdict` 原文（通过 / 失败 N 次 / 运行中断：…）。不用 tooltip 作为唯一入口（键盘与触屏不可达）。概览页「结论」行同口径。

### D5 页签顺序与默认页

`tabs` 重排为「概览 / 截图 / 报告」，`view` 默认 `overview`；首屏只请求 `meta`。连带把底部「共 N 次工具调用」的取值改为 `meta.summary.tool_calls`，否则默认概览下会显示 `0`。

### D6 词元与 K/M/B

`tokenParts()` 从 `modules/dashboard/helpers/` 上移到 `shared/helpers/units.ts`（零行为变化），同文件新增 `formatToken(value)` 拼 `num + unit`。报告页卡片与概览用它；dashboard 只改 import 路径与测试位置。

### D7 时长格式

新增 `shared/helpers/duration.ts::formatDuration(ms)`：先 `Math.round(ms / 1000)`；`< 60` → `45s`；`< 3600` → `5min19s`；否则 `1h30min20s`；非有限或负值返回空串（调用方不渲染）。工具卡保持现有 `1203.4 ms` 文案（量级不同，不换成分钟）。

### D8 退役 trace 面板

删除 `tracePart` / `ensureTrace` / `timeline` / `openCalls` / `toggleCall` / `stepMap` 及其模板与 CSS，`AppTooltip` import 一并移除；`types.ts` 里的 `ReportTracePart` / `ReportSpan` 保留（仍描述文档结构，后端分段继续返回）。

## 模块边界约束

- `engines/ae_harness/event/` 只加纯函数，不 import `backend.*` / `django.*`；全仓不写注释。
- 前端不跨模块 import：共享数值助手放 `shared/helpers/`，report-generator 只从 `shared/` 取。
- 不写数据库、不改接口路径与信封、不改 `openspec/openapi.yaml`（本变更无接口变化）。

## Risks / Trade-offs

- [旧报告没有新字段] → 前端按缺失降级为「N 次调用 · M 个角色」；delta spec 有专门场景守这条。
- [模型轮次跨子目标导致归属偏移] → 只保证 `Σ 子目标耗时 ≤ 总耗时`，差额作为非调用开销，不摊派；验收时用真实报告核对量级。
- [标签 20px 与「卡片沿用 BUG 概览那套」张力] → 在 delta spec 里登记为报告页特例，共享组件与其它页面不动。
- [`tokenParts` 搬家漏改 import] → 全仓只有 2 个源码 import 与 1 个测试 import，搬家后 `npm run typecheck` 兜底。
- [删 trace 面板误伤截图放大] → 放大浮层是模板里独立的一段，删除时逐块核对；规格把放大能力单独立为 ADDED 需求。

## Migration Plan

无数据迁移。新跑的报告自动带耗时字段，旧报告保持现状。回滚只需 revert 引擎的三处调用与前端渲染，字段为可选、不破坏解析。
