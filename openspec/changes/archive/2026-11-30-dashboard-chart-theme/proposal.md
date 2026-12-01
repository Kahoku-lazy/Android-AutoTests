## Why

仪表盘的三个图表组件（`ModelLineChart` / `TodayUsageChart` / `TrendBarChart`）各自从零拼一份 ECharts option，其中「主题部分」逐字重复：`grid` 3 份完全一致、`axisLine #e8ecf1` 3 份、`splitLine #f0ede8` 3 份、`axisLabel #999` 6 份、`fontFamily + fontSize` 这一对出现 18 次。三个文件的 script 占各自行数的 85%–93%（98/112、177/191、78/92），其中约一半是这份样板。改一次网格边距或轴色要改三处，任一处漏改就会出现三个图不同款而没人发现。

## What Changes

- 新增模块内图表主题 `modules/dashboard/helpers/chartTheme.ts`：集中字号字体对、`grid`、轴线与刻度线颜色、`tooltip` / `legend` / `axisLabel` 的基础对象，以及 5 个此前散落在组件里的裸色值（`#1e1e24`、`#999`、`#e8ecf1`、`#f0ede8`、`#fffef5`）与两个品牌色（`#6BCB77`、`#FFB5A7`）。
- 三个图表组件改为「主题铺底 + 各自只写数据形状」：保留各自的 formatter、series、动画细节，不改任何视觉参数。
- MUST 保持渲染结果逐像素不变：所有取色、间距、字号、动画参数与改动前一致，仅改变这些值的来源。
- MUST NOT 把该主题提升到 `shared/`：目前只有仪表盘三个图在用，跨模块推广是另一个变更。

## 关联文档

`ARCH-仪表盘数据与文件链路-2026-11-30.html`（文件链路图：模块私有 · 模板 层的三个图表组件，与逻辑层 `helpers/`）。本变更不新增接口、不改 props、不改 DOM 结构。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）

纯重构：图表对外行为、props、渲染结果均不变，因此不新增也不修改 spec；`.openspec.yaml` 置 `skip_specs: true`。

## Impact

- 前端：新增 `frontend/src/modules/dashboard/helpers/chartTheme.ts`；改 `components/{ModelLineChart,TodayUsageChart,TrendBarChart}.vue`
- 依赖方向：`components → helpers`，与既有 `components → ../helpers/hourlyPoints` 同向，不新增跨层依赖
- 接口与数据：无改动；`chartFont.ts` 的引用点由 3 个组件收敛为 1 个主题文件
- 测试：既有 `frontend/tests/dashboard/**` 不涉及 option 结构，预期不受影响
