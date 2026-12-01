## Why

仪表盘的字号此前是「跟着全站刻度走」：正文 14、注释 12、标题 16–24 混用，导致同一张卡里正文比标题还小、时间戳与正文同号。放进手绘字体之后这个问题更明显——手札体在中文字号偏小时笔画会糊，12/14 基本读不清。

需求方给定三档：**正文 20、时间与注释 16、组标题 24**（「平台概览」这类章节标题即组标题）。

## What Changes

- 仪表盘内定义三个本地档位变量 `--dash-text`(20) / `--dash-meta`(16) / `--dash-title`(24)，值全部取自 T0 令牌（`--app-size-lg/md/xl`），不引入裸字号。
- 41 条 `font-size` 声明按角色换成档位变量：正文（列表正文、描述、值、空态、动作）→ `--dash-text`；时间戳、标签、eyebrow、页脚、单位、chip → `--dash-meta`；章节标题、卡片标题、区块标题 → `--dash-title`。
- MUST NOT 改动数字档：KPI 数值 42px、账单 hero 值 24px、编号 12px（24×24 画布内）保持原样。
- MUST NOT 改动共享件（`KpiCard` 等）的字号，避免影响其它模块。

## 关联文档

`ARCH-仪表盘数据与文件链路-2026-11-30.html`（样式层 `DashboardView.style.css`、模板层 `ActivityTimeline` / `TaskResultPanel` / `StatsCard`）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）

纯样式刻度调整，不改结构与数据，`skip_specs: true`。

## Impact

- 前端：`modules/dashboard/DashboardView.style.css`、`components/{ActivityTimeline,StatsCard,TaskResultPanel}.vue`
- 视觉：字号整体上移一档，卡片内文字可能换行增多、行高需跟随；需在 `/dashboard` 实测
- 图表：canvas 的 16px 正好落在「时间与注释」档，与本次口径一致，无需改
