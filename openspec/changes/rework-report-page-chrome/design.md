## 背景

报告页头当前把「返回报告列表」按钮和标题塞在同一行，标题显示 Agent 名（`meta.title` = `UI执行`）而不是用例名；顶部指标是六格灰底小格子；正文混用等宽字体与品牌字体。报告列表行里明明已经有 `case_label`（`H6810 定时功能测试（UI 验证）`）与编排字段，只是没传进文档。

## D1 用例信息由后端并入 `meta`

`report_inventory` 的 SOP 行补 `orchestration` 字段（任务表已有该列）；`report_documents` 新增 `report_row(user_id, run, name)` 复用给鉴权与 `meta`：

```
meta.case = {case_label, task_title, orchestration, workflow_kind, device}
```

视图层只查一次行，`visible_report` 与 `document_part(row=...)` 共用，避免建两次清单。旧报告没有 `case` 段时前端逐级回退（`case_label` → `task_title` → `meta.title` → `meta.task`）。

## D2 页头只放标题与标签

`WorkbenchHeader` 增加 `#title-extra` 插槽（标题后、同一行），用于放编排标签；`#actions` 保留但本页不再使用。返回按钮移入内容区首行，与 `.rv-path` 同一行右对齐。

## D3 指标换成 KPI 卡片

直接复用 `shared/components/KpiCard.vue`（`variant="kpi"`、`skin="flat"`、`clickable: false`），六项各配形状与语义色：结论（circle，通过=成功色/失败=危险色）、耗时（diamond）、工具（square）、失败（triangle）、截图（diamond）、Token（square）。布局用 BUG 概览的 `.kpi-row` 网格（6 列，窄屏降 3/2）。

卡片内部字体沿用 BUG（`--app-font-card-title` / `--app-font-card-number`），这是审阅确认的例外。

## D4 字体与字号收口

报告页除 KPI 卡片外统一 `--app-font-sans`（鸿蒙）：

- 标题 18 / `--app-font-weight-bold`：页头标题、区块标题；
- 正文 16 / 常规：报告树里的段落、工具名字段、截图详情正文；
- 标签 14 / 常规：路径、计数、chip、图例。

去掉 `.rv-card__no` / `.rv-card__tool` / `.rv-card__meta` / `.rv-path` / `.rv-foot` 等处的 `--app-font-mono`。

## D5 规则落文

新增 `.agents/rules/frontend/layout.md`：页头不是工具栏（只放图标/标题/标题后缀/只读状态），返回类按钮必须在内容区首行；`WorkbenchHeader` 的 `#actions` 只接受不可点标记。`frontend/AGENTS.md` 规则索引补一行。

## 风险

- [旧报告没有 case 段] → 三级回退，且标签为空不渲染。
- [KPI 卡片字体与本页其它字体不一致] → 审阅已确认卡片照搬 BUG；卡片以外统一鸿蒙。
- [多一次清单查询] → 视图原本就为鉴权建一次清单，本次复用它，查询次数不变。
