## 1. 建图表主题

- [x] 1.1 新增 `frontend/src/modules/dashboard/helpers/chartTheme.ts`：导出 7 个色值常量（`CHART_INK` / `CHART_AXIS_TEXT` / `CHART_AXIS_LINE` / `CHART_SPLIT_LINE` / `CHART_ITEM_BORDER` / `CHART_SUCCESS` / `CHART_FAILED`）、系列色板 `CHART_SERIES`、today 图面积色 `CHART_ACCENT_RGB`；验证：文件只有常量与工厂函数，不 import 任何组件。
- [x] 1.2 导出工厂函数 `chartTextStyle` / `chartBase` / `chartMotion` / `chartTooltip` / `chartLegend` / `chartAxisLine` / `chartSplitLine` / `chartAxisLabel`，取值与三个组件现有字面量逐项一致；验证：`npm run typecheck` 通过。

## 2. 迁移三个组件

- [x] 2.1 `TrendBarChart.vue`：`buildOption` 改为 `{ ...chartBase(), ...chartMotion(), tooltip: chartTooltip({ axisPointer: { type: "shadow" } }), legend: chartLegend({ itemGap: 20 }), ... }`，两个 series 的颜色改用 `CHART_SUCCESS` / `CHART_FAILED`；验证：`npm run typecheck` + 人工 diff 无数值变化。
- [x] 2.2 `ModelLineChart.vue`：`COLORS` 改用 `CHART_SERIES`；legend 加 `type: "scroll"`；x/y 轴改用 `chartAxisLine` / `chartAxisLabel` / `chartSplitLine`；验证：同 2.1。
- [x] 2.3 `TodayUsageChart.vue`：双 y 轴、`axisPointer.label.formatter`、`itemStyle.borderColor`、面积渐变改用主题常量（`CHART_ITEM_BORDER`、`CHART_ACCENT_RGB`）；验证：同 2.1。
- [x] 2.4 三个组件不再直接 import `CARD_FONT_FAMILY` / `CARD_FONT_SIZE`；验证：`grep -r "chartFont" frontend/src/modules/dashboard/components` 无结果。

## 3. 门禁

- [x] 3.1 类型与静态检查；验证：`npm run typecheck` + `npm run lint` 0 error。
- [x] 3.2 单测；验证：`npm test`（vitest）既有 `frontend/tests/dashboard/**` 全绿。
- [x] 3.3 风格门禁；验证：`npm run lint:styles` + `npm run lint:lines` 通过。
- [x] 3.4 规格校验；验证：`openspec validate dashboard-chart-theme --strict` 通过。

## 4. 文档同步

- [x] 4.1 `ARCH-仪表盘数据与文件链路-2026-11-30.html` 的文件链路图：`chartFont.ts` 引用数由「被 3 处 import」改为「被 1 处 import」，并在「文件说明」表补 `chartTheme.ts` 一行；验证：图与表口径一致。
## 5. 契约快照

- [x] 5.1 新增 `frontend/tests/dashboard/p1/chartOption.spec.ts`：mock `useECharts` 捕获 `buildOption()`，对三图 option 做归一化快照（函数替换为 `[function]`），并对 grid / 轴色 / 系列色做显式断言；验证：该文件 4 条用例通过，快照 3 份生成。
- [x] 5.2 主题契约：`chartGrid` / `chartBase` / `chartAxisLabel` 的取值断言，本次即由它抓出 `CARD_FONT_SIZE` 实为 16 而非 12；验证：同上。
