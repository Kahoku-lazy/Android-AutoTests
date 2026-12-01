## Why

仪表盘是唯一一个「卡内用 TaskPilot 手绘字体、页面骨架用系统字体」混搭的页面：卡片正文是 `--app-font-card`，图表 canvas 用同一套字体栈，但章节标题、副标题、`ActivityTimeline` 整块仍走 `--app-font-display`（= `--font-body`，HarmonyOS），中文字形与卡内明显不是一套。同一屏里两套字形并排，读者第一眼就会觉得“没对齐”。

页标题「仪表盘」用的是品牌字体 `--app-font-brand`（Ziku FeiYang），属于品牌识别，本次不动。

## What Changes

- `.dashboard-workbench` 根节点统一 `font-family: var(--app-font-card)`，并同时把 `--el-font-family` 覆盖成同一个值，让页面内 Element Plus 组件里的文字也跟随。
- 两处显式写了 `--app-font-display` 的标题改为 `--app-font-card-title`：`.chapter-title`、`.timeline__title`。
- MUST 保持页标题「仪表盘」为 `--app-font-brand`，MUST NOT 影响其它页面（改动只落在仪表盘的 scoped 样式与 `ActivityTimeline.vue` 内）。
- KPI 数字仍用 `--app-font-card-number`（Cabin Sketch）：它是「卡片数字」这一档，本来就在手绘字体族内，本次不覆盖。

## 关联文档

`ARCH-仪表盘数据与文件链路-2026-11-30.html`（模板层 `TaskResultPanel` / `ActivityTimeline`、样式层 `DashboardView.style.css`）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）

纯样式口径统一，不改结构、不改数据，`skip_specs: true`。

## Impact

- 前端：`modules/dashboard/DashboardView.style.css`（根节点字体 + 章节标题）、`modules/dashboard/components/ActivityTimeline.vue`（标题字体）
- 影响面：仅仪表盘页；`WorkbenchHeader`（页标题）不动，其它模块不受影响
- 视觉：页面骨架的中文改用手札体，字宽会变，可能有换行位移
