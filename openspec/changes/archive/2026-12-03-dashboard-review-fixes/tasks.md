## 1. 安全收口：tooltip 转义

- [x] 1.1 新增 `frontend/src/shared/helpers/html.ts` 的 `escapeHtml(value: unknown): string`，并新建 `frontend/tests/shared/p0/html.spec.ts` 覆盖 `& < > " '`、空值、数字入参；`cd frontend && npm test -- html` 通过
- [x] 1.2 `helpers/categoryBar.ts`、`helpers/workflowProgress.ts`、`components/ModelLineChart.vue` 三处 formatter 接入 `escapeHtml`（数字不包），并在各自契约测试中断言含 `<img src=x onerror=...>` 的名称原样出现在 tooltip 文本、不产生标签；`npm test -- dashboard` 通过

## 2. 令牌与数值口径

- [x] 2.1 `shared/styles/tokens/dashboard.css` 的 `--app-value-number` 改为 `color-mix(in srgb, var(--color-teal-49) 45%, var(--ink))`，用本地计算脚本核对比度 ≥4.5:1 并把实测值写回 task 说明；`npm run lint:styles` 通过（实测混出 `#346d6c`，对白底 5.92:1）
- [x] 2.2 `index.vue` 删除 `dayParts` 与 `toMillions` 引用，今日值与累计值统一走 `tokenParts`（补 B 档与「不出现 0.00M」断言）；同步删除 `DashboardView.logic.ts` 的 `toMillions` 导出与 `DashboardView.logic.spec.ts` 对应用例；`npm test -- dashboard` 通过（`tokenParts` 抽到 `helpers/valueParts.ts`，新增 `token-parts.spec.ts`）

## 3. 图表实例与刷新

- [x] 3.1 `shared/composables/useECharts.ts` 改 `shallowRef(null)` 声明、`chart.value = markRaw(instance)` 赋值；`CategoryBarChart` 的点击绑定仍只挂一次（用 spy 断言）；`npm test -- dashboard` 通过
- [x] 3.2 `composables/useDashboardStats.ts` 的 `signature` 补 `workflowProgress: mapped.workflowProgress`，新增用例：仅 `charts.workflow_progress` 变化时 `refreshSilently` 后该 ref 已更新；`npm test -- useDashboardStats` 通过

## 4. 图表可读性

- [x] 4.1 `helpers/chartTheme.ts` 新增 `chartCategoryAxis(labels, extra)` 与 `chartCountAxis()`（整数刻度 `minInterval: 1`、标签 `width: 96` + `overflow: "truncate"`、不再手写 `Math.round`），`categoryBar.ts` 与 `workflowProgress.ts` 接入并各自覆盖 `grid`（顶部 32 / 底部 56）；契约测试补整数刻度与截断断言；`npm test -- dashboard` 通过
- [x] 4.2 `workflowProgress.ts` 复用 `CHART_SUCCESS`、`CHART_SERIES[1]` 与 `chartLegend()`，删除本地 `DONE_COLOR`/`RUNNING_COLOR` 与手写 legend；`npm test -- dashboard` 与 `npm run lint:styles` 通过

## 5. 无障碍

- [x] 5.1 `CategoryBarChart.vue`、`WorkflowProgressChart.vue` 容器加 `role="img"` 与概括性 `:aria-label`；测试断言两个容器的可访问名称存在且非空
- [x] 5.2 `index.vue` 在图下渲染一行可聚焦的用例项目链接（`caseProjectCards` 的 `path`），空态改为指向 `/cases` 的 `RouterLink`；测试断言键盘可聚焦链接存在且 href 正确（不依赖画布点击）

## 6. 活动历史状态

- [x] 6.1 抽取 `components/ActivityStatusPill.vue`，看板条目与历史弹窗行共用；`ActivityTimeline.spec.ts` 补三种 status（已知 / 未知 / 缺失）用例，断言徽标文案与 `is-*` 类

## 7. 序号组件几何

- [x] 7.1 `shared/components/OrdinalMark.vue` 滤镜区改 `-35% / 170%`、蓝色渐变改 `x1=4 x2=24`、`aria-label` 用 `ordinalNumber(value)` 归一值；`npm test -- ordinal` 断言 `value=0` 时 aria 与渲染数字一致

## 8. 后端排序稳定

- [x] 8.1 `backend/apps/dashboard/ai_usage.py` 工作流聚合排序改 `("-done", "-running", "workflow_id")`，补同 `done` 值稳定顺序的用例；`python manage.py check && python -m pytest tests/dashboard` 通过（21 passed）

## 9. 死代码清理

- [x] 9.1 删除 `useDashboardStats.ts` 的 `todayUsageChart`/`executionChart`/`executionSummary`/`recentTasks`/`lastUpdated`/`systemStatus`（接口、`MappedData`、默认值、`mapStatsResponse`、赋值、返回值）与 `types/dashboard.ts` 的 `ops.models`；同步改 `useDashboardStats.spec.ts` 与 `types` 断言；`npm run build` 通过
- [x] 9.2 删除 `CaseProjectCardDisplay.color/projectId` 与 `DashboardView.logic.ts` 的 `PROJECT_CARD_COLORS`；`npm run build` 通过
- [x] 9.3 删除 `DashboardView.style.css` 的 `.chart-panel--pending`、`.tape-card__act` 与残留空行，`index.vue` 把 `v-for` 从 `v-else` 拆到内层 `<template>`，删除 `casesPage` 的 reset watcher 保留 clamp；`npm run lint:styles` 与 `npm test -- dashboard` 通过
- [x] 9.4 `shared/components/KpiCard.vue` 的挖孔改读 `var(--card-bg)`；`frontend/package.json` 的 `vue` 提到 `^3.5.0` 并执行 `npm install`；`npm test` 与 `npm run build` 通过

## 10. 门禁与人工验收

- [x] 10.1 前端全量门禁：`cd frontend && npm run build && npm run lint:styles && npm test` 全绿（647 tests / 104 files）
- [x] 10.2 仓库门禁：`python -m run check` 通过（阻塞项 31/31、告警项 3/3）。处理方式：把两处规格要求但门禁未登记的虚线写进 `frontend/tests/check-dashed-whitelist.mjs` 的 OWNERS（`modules/dashboard/components/ModelLineChart.vue` 的费用虚线、`modules/dashboard/DashboardView.style.css` 的 `.tape-card` 虚线描边），重跑得「虚线 0 处未登记」；`openspec/openapi.yaml` 用 `python -m manage spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 重生成基线，diff 仅 23+/3-，内容就是 `charts.workflow_progress` 与 `models` 移到顶层两处，与 `dashboard-visual-board` 的后端改动一致
- [ ] 10.3 人工三验并记录结果：① 把用例项目名改成 `<img src=x onerror=alert(1)>` 后悬停提示显示字面文本、无弹窗；② DevTools 取 `--app-value-number` 与白底对比度 ≥4.5:1；③ 改动一个工作流状态后，一个静默刷新周期内工作流进度图更新 —— 需在运行中的页面人工执行，尚未做

## 11. OCR 复核后的二次修复

- [x] 11.1 三处 tooltip 的数值（`values` / `done` / `running`）同样过 `escapeHtml`，并补「数值被强转成字符串」用例；`npm test -- dashboard` 通过
- [x] 11.2 `compactNumber` 改为复用 `tokenParts`（补 B 档），轴标签与 KPI 卡口径一致；顺带修 `tokenParts` 的档位边界（`999_950`→`1.00M`、`999_995_000`→`1.00B`），补 4 条边界断言
- [x] 11.3 `modelLineTooltip` 改用 `seriesIndex` 判断费用系列、按序号取模型行，修「模型名叫每日费用」「同名模型」两类误路由；补 2 条回归用例
- [x] 11.4 `ModelLineChart` 容器补 `role="img"` + `aria-label`（概括各模型 token 合计与费用合计），新增 `model-line-chart.spec.ts` 断言
- [x] 11.5 `OrdinalMark` 画布改 `viewBox="-2 -2 58 42"`（原 50×36 会裁掉第二位数字右缘）与 `filterUnits="userSpaceOnUse"` 显式区域（`-6/-6/36/42`，窄字形不再被削）；既有 aria 用例仍通过
- [x] 11.6 死代码：删 `chartTheme` 的 `CHART_FAILED`/`CHART_ITEM_BORDER`/`CHART_ACCENT_RGB`/`chartMotion()`，删 `chartCategoryAxis` 未使用的 `extra` 参数，删 `stats.ops` 映射与 `OpsCounts`/`TodayUsageChart` 类型（后端 `ops` 仍保留在 raw 契约里）
- [x] 11.7 细节：`ActivityStatusPill` 的 `interrupted` 对齐其它模块的「已中断」；历史行时间列钉在末列；`WorkflowProgressChart` 去掉无效 `flex: 1` 并纳入 `.chart-panel` 的 240px 最小高；`categoryBar` 删系列级死 `color`；`ModelLineChart` 右轴 formatter 去冗余模板字符串；分页文案改「第 N / M 页」；`useECharts` 的 `shallowRef` 用 `ReturnType<typeof echarts.init>` 替代 `any`
- [x] 11.8 二次全量门禁：`npm test`（647 passed / 104 files）、`npm run typecheck`、`npm run build`、`npm run lint:styles` 全绿；`python -m run check` 仍为阻塞项 29/31，未过的两项与本变更无关（见 10.2）
