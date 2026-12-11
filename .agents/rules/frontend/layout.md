# 页面版式规则

> 层级：根 `AGENTS.md` → `frontend/AGENTS.md`「前端规则 / 6. 页面版式」→ **本文件**。
> 起因：报告详情页把「返回报告列表」塞进页头标题行，页头变成工具栏（2026-12-11 修正）。

## 1. 页头不是工具栏

`WorkbenchHeader` 只承载身份信息：图标、标题、标题后缀（如编排标签）、只读状态标记。

- 页头 MUST NOT 放返回 / 导航 / 提交 / 导出 / 删除 / 重跑这类动作按钮。
- 从列表进入的详情页，返回类按钮 MUST 放在内容区首行：与内容左边界对齐、右对齐排布、与主体内容同宽。
- `WorkbenchHeader` 的 `#actions` 插槽只接受不可点的状态标记；放按钮视为版式问题，review 直接打回。
- 标题后缀（例如编排标签）用 `#title-extra` 插槽，与标题同一行，MUST NOT 用第二个标题行重复表达。

## 2. 顶部指标用 KPI 卡片

详情页顶部的数字指标 MUST 用 `shared/components/KpiCard.vue`（`skin="flat"`）排布：每项一张，用形状与语义色区分，宽屏一行排开、窄屏折行。

MUST NOT 用一排无装饰的灰底小格子充当指标区。卡片内部字体沿用 BUG 概览那套（手写体标题 + 卡片数字体），这是平台既有语言，不随本文件第 3 条变。

## 3. 字号三档、一种正文字体

页面正文 MUST 只用三档字号：**标题 18 / 正文 16 / 标签 14**；字重**只有标题加粗**，正文与标签保持常规。

| 档位 | 用途 | 令牌 |
| --- | --- | --- |
| 标题 | 页头标题、区块标题 | `--app-size-18` + `--app-font-weight-bold` |
| 正文 | 段落、表格单元、详情正文 | `--app-size-md`（16）+ 常规 |
| 标签 | 路径、计数、chip、图例、辅助说明 | `--app-size-14` + 常规 |

正文字体 MUST 是鸿蒙（`var(--app-font)` = `App Sans`）。等宽字体（`--app-font-mono`）、手写体（`--app-font-hand`、`--app-font-card-title`）、品牌字体（`--app-font-brand`）MUST NOT 用于正文与标签；KPI 卡片内部除外。

## 4. 自检

- 浏览器里量 `getComputedStyle(el).fontFamily`：正文与标签必须落在 `App Sans` 上。
- 页头范围内 `querySelectorAll("button, a")` 应为 0（图标与标题之外不放可点元素）。
- 指标区应该能数出与指标数相同的 `.kpi-card`。
