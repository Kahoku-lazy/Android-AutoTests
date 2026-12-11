## Why

报告详情页的页头承担了不该承担的职责：「返回报告列表」按钮挤在标题行右侧，标题又显示 Agent 名（`UI执行`）而不是用例名，看报告不知道看的是哪条用例。顶部指标是一排灰底小格子，与平台其它页面（BUG 概览）的卡片语言不一致；正文里还混着等宽字体与品牌字体，字号也不统一。

## What Changes

- **页头只放标题**：删掉页头里的「返回报告列表」按钮，挪到内容区首行（右对齐）。
- **标题换成用例名 + 编排标签**：`H6810 定时功能测试（UI 验证）` + `SOP` 标签；数据由报告文档 `meta.case` 提供（用例名 / 标签 / 编排 / 设备 / 类型），后端从报告列表行合并。
- **顶部指标换成 BUG 概览的 KPI 卡片**（`KpiCard`，`skin="flat"`，不同形状与语义色）；卡片内部字体照搬 BUG 那边。
- **字体收口**：报告页除 KPI 卡片外一律鸿蒙（`--app-font-sans`），标题 18 / 正文 16 / 标签 14，只有标题加粗。
- **规则落文**：新增 `.agents/rules/frontend/layout.md`，禁止把返回/导航/提交类按钮放进页头，并在 `frontend/AGENTS.md` 规则索引里登记。

## 关联文档

规则：`.agents/rules/frontend/layout.md`（新增）。样式参照：`modules/bug-manager/index.vue` 的 BUG 概览与 `shared/components/KpiCard.vue`；字体参照 `theme-assets/font-assets.md`（`App Sans` = HarmonyOS Sans SC）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`：新增「报告页头只放标题与编排标签」「顶部指标用卡片」「报告页字体与字号口径」三条要求；`meta` 分段新增 `case` 用例信息。

## Impact

| 面 | 影响 |
| --- | --- |
| 后端 | `report_inventory.py`（行里补 `orchestration`）、`report_documents.py`（`report_row` + `meta.case`）、`views.py`（一次查行、复用给文档分段） |
| 前端 | `shared/helpers/orchestration.ts`（编排标签单点实现，task-list 改为引用）、`WorkbenchHeader.vue`（标题后缀插槽）、`viewer/index.vue`、`viewer/index.style.css`、`viewer/types.ts` |
| 规则 | 新增 `.agents/rules/frontend/layout.md`，`frontend/AGENTS.md` 增一行索引 |
| 兼容 | `meta.case` 为增量字段，旧报告没有该字段时标题回退到 `meta.title`/`meta.task` |
