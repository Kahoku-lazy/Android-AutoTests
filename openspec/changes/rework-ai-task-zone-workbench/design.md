## Context

四页当前各写各的壳子，实测（2026-12-03，1600×1000，真实数据）：

| 度量 | 实测 | 位置 |
| --- | --- | --- |
| 任务表容器 / 内容宽 | 1246px / 1720px，操作列出屏 | `task-list/components/TaskBoard.vue` 13 列；`workbench-theme.css` 的 `.sketch-sheet{overflow:hidden}` |
| BUG 首屏可见行 | 1 行（概览 234px + 分布 370px） | `bug-manager/index.vue` 两个并列 `.doc-section` |
| 报告 / 任务首屏行数 | 4 行 / 8 行 | 3 张 KPI 卡 234px；分页在表上方 |
| 项目卡层级 | 名称手写 16px，描述 20px | `SketchCard` 的 title 取 `--app-size-md`、desc 取 `--app-size-sm`，而模块令牌里 `sm=20px`、`md=16px` |

令牌层现状：真值只能写在 `shared/styles/tokens.css` 与 `shared/styles/tokens/*.css`；模块与组件样式只写 `var()`；新增色值须登记 `frontend/tests/token-values.json`；`frontend/tests/check-style-gates.mjs` 已用 G1–G14 与「批 5 / 批 6」把这条规则变成硬门禁。四个模块令牌文件（`task-list.css` / `bug-manager.css` / `case-manager.css` / `report-generator.css`）以各页根类为作用域，`--app-size-sm=20px`、`--app-size-md=16px` 与本页口径一致。

并行在途：`report-document-rendering` 会改报告的打开方式与 `view_kind`，本单不碰报告行打开与查看页；`overlay-taxonomy` 负责浮层口径，本单不新增浮层；`rework-data-zone-workbench` 正在为数据组新增一个分段 chip 共享件，本单因此**不**自建分段控件，复用现有 `FilterTabs`（已支持 `count`）。

## Goals / Non-Goals

**Goals:**

- 四页收成同一骨架：页头（含主操作）→ 状态条 → 单工具条 → 数据区 → 底栏分页。
- 概览由共享状态条 `StatStrip` 承担，替代四页各自的大卡片统计。
- 任务表 13 列压到 8 列，动作列吸附右侧，1600×1000 下整表不出横向滚动、首屏 10 行。
- 把「令牌先行」写成可验收的约束：新增视觉值先登记令牌层，消费点只有 `var()`，`lint:styles` 0 处。

**Non-Goals:**

- 不改字号刻度：实测 8 列在正文 20px 下只需约 1200px < 1246px，取消原方案「正文降到 16px」的例外（见 D2）。
- 不补 `/tasks/:id` 任务详情（P1 独立变更），本单把附件 / 耗时 / 费用移出列表但不接管它们的落点。
- 不改报告的行打开方式与查看页（属 `report-document-rendering`）；不改 `/reports` 的路由。
- 不做批量操作、深色主题、列偏好持久化（P2）。
- 不改后端接口、权限与业务口径。

## Decisions

### D1 骨架五段 + 主操作进页头

页头复用 `WorkbenchHeader`（已有 `#actions` 插槽），四页把主操作放进去；工具条只放筛选。备选「主操作留在工具条首」被否：筛选与写操作混排会让首屏出现两个视觉焦点，且四页位置不一致。

### D2 不降表格正文字号

原方案建议正文 20 → 16px 以换取密度。实测当前 13 列总宽 1720px，按 8 列重排后约为 80+180+110+180+120+150+200+180 = 1200px，已小于容器 1246px；首屏行数由「删掉概览块」解决，不需要动字号。因此本单**不**新增「登记页 16px」例外，`frontend-l4-data-surface` 的表头 16 / 正文 20 口径保持不动。

### D3 状态条做成共享件，不复用 KpiCard

新增 `shared/components/StatStrip.vue`：props 为 `segments[{key,label,count,color}]`、`total`、`metrics[{label,value}]`、`loading`、`emptyText`，另给 `#extra` 插槽放「分析」入口。令牌走平台层 `--comp-stat-*`（写进 `tokens.css`），四页共享一份定义。

不复用 `KpiCard` 的理由：`KpiCard` 是「一卡一数」，四张卡就是 604px 的来源；且它带微倾与硬影，横排四张会把首屏撑开。`KpiCard` 保留给仪表盘与入口卡，不动其默认外观。

### D4 任务表列映射与吸附

8 列：编号 80 / 工作流 180 / 种类·编排 110 / 用例 180 / 执行状态 120 / 设备 150 / 创建人·时间 200 / 操作 180。`AppTable` 传 `fixed="right"` 给操作列，`tableLayout="fixed"`，长文本走 `showOverflowTooltip`。附件、耗时、费用三列移出列表；数据仍在 `TaskRecord` 上，P1 详情页直接消费，不删字段。

### D5 BUG 分布默认折叠而不是删除

分布图整体收进一个默认收起的「分析」区，展开后仍渲染原环形图与柱图。这样 `bug-ticket-management` 的「分布环形图中心文字居中于圆心」仍然可验收，同时把 370px 还给数据表。备选「直接删图」被否：会连带删掉一条已登记的可验收要求，且 P2 还要重建。

### D6 用例 Hub：修 SketchCard 内部层级，不新造卡片

`SketchCard` 的唯一消费方是 `ProjectList.vue`（全仓复核）。把标题改取大档（`--app-size-lg` 20px / 800）、正文改取小档（`--app-size-md` 16px）、meta 取 16px，即可把「名称小、描述大」翻正，无需新组件、也不违反「卡片外观来自 shared 零件」。删除键由常驻 `×` 改为 `⋯` 菜单项；`deletable` 仍保留给其他潜在消费方。

同时退役「操作带 + 分区虚线」：新建项目与搜索进页头。

### D7 令牌先行的落地流程

1. 先盘点：新样式需要的每个值先在 `tokens.css` / `tokens/{module}.css` 里找同名令牌。
2. 找不到就登记：颜色与语义值写进令牌层并同步 `token-values.json`；几何值优先复用 `--app-space-*` / `--app-radius-*` / `--app-size-*`，确实没有才新增 `--comp-stat-*` 这类组件令牌。
3. 消费点只写 `var()`；`modules/**` 与 `shared/components/**` 不出现字面量。
4. 门禁：`npm run lint:styles` 0 处；`git diff` 里新增行不得出现十六进制色值与裸 px。

### D8 复用 FilterTabs 承载分类 chip

`FilterTabs` 已支持 `tab.count`，BUG 分类与报告来源都可直接用；不在本单另建分段控件，避免与 `rework-data-zone-workbench` 正在新增的 chip 件重复。

## 模块防火墙自检

- 纯前端变更：不新增跨 App import，不读写数据库，不新增接口调用；四个模块只消费既有 API 客户端与共享件。
- 表格仍走 `AppTable` + `usePagination`，不新增第二套表格或分页实现。
- 新增的共享件 `StatStrip` 只依赖令牌与 Vue，不反向依赖任何模块。

## Risks / Trade-offs

- [并行会话同时改 `frontend/**`] → 本单只落 4 个模块、`StatStrip`、`SketchCard`、`tokens.css` 与 `token-values.json`；改前先取 `git status` 基线，改后逐文件复核 diff，冲突时重排而不是覆盖。
- [8 列在 20px 下仍挤] → 列宽用 `min-width` + `text-overflow: ellipsis`；实测合计 1200px 留 46px 余量；如仍溢出不降字号，先压「种类·编排」与「设备」。
- [删掉 `TaskStatsStrip` 后测试引用悬空] → 同批删除组件与引用，并补 `StatStrip` 组件用例。
- [SketchCard 改动影响面] → 唯一消费方 `/cases`，回归该页 7 张卡；`deletable` 行为保留。
- [BUG 表头去图标与列配置 `icon` 字段冲突] → 同步改 `BUG_TABLE_COLUMNS`（移除 icon）与相关断言，避免残留死字段。
- [状态条在加载期抖动] → 固定高度 + 骨架占位，加载与有数据两态同高。
