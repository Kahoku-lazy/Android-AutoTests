---
name: doodle-craft
description: |
  控件样式库 — 按类别整理（卡片 / 按键 / 文本框 / 下拉框 / 开关 / 表格 / 弹窗 / 标签 / 状态 / 布局 / 装饰），一种样式一个 md 文件，颜色 / 字号 / 圆角 / 阴影等变体写在同一文件里；所有值直接给出，不引用令牌。
  Keywords: 控件样式, 组件样式, 按钮样式, 卡片样式, 表格样式, 输入框样式, 弹窗样式, 下拉框样式, 标签样式, 设计手册, 默认颜色, 默认字号, Doodle Craft, doodle, 涂鸦风
  Trigger: 要做或改某个控件（卡片 / 按钮 / 输入框 / 表格 / 弹窗 / 下拉 / 标签 / 状态件…）的样式、要查它的默认颜色与字号、要看这套涂鸦手绘风怎么落地时。
---

# Doodle Craft 控件样式库

按「类别目录 → 一种样式一个文件」组织。同一个样式的**颜色 / 尺寸 / 状态变体写在该文件内**，不跨文件。所有取值直接写在文档里，没有令牌层。

## 一眼取值（全局默认）

| 项 | 默认值 |
| --- | --- |
| 纸底 | `#f3efe2`（暖白，非纯白） |
| 卡底 | `#f7f3e8` |
| 墨色描边 | `#1e1e24`；细边 `1px`、主描边 `2.5px` |
| 字号 | 正文 `20px` / 700；标题 `24px` / 700；小标签与按钮 `16px` / 700；卡片内次级文字与标签 `12–14px`；大数字 `32px`；品牌级 `48px` |
| 字体 | 正文 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；卡片标题 `"App Hand", …`（手写体）；大数字 `"App Num", …`；品牌位 `"App Brand", …`；代码与编号 `Consolas, "Cascadia Mono", ui-monospace, monospace` |
| 圆角 | 按钮 `4px 8px`；纸角 `2px`；卡片与浮层 `6px 10px`；胶囊 `4px 10px 6px 8px`；表格 `4px 10px`；表纸 `2px 6px 2px 4px` |
| 阴影 | 硬偏移，模糊半径恒为 `0`：单阶 `4px 4px 0 0`；强调三阶 `4px / 8px / 12px` |
| 间距 | `4 / 8 / 16 / 24 / 32 / 48`，不写其它值 |
| 动效 | `0.12s` / `0.15s` / `0.25s`，`ease`；动 `transform` 的一律带 `prefers-reduced-motion: reduce` 降级 |
| 彩笔（描边 / 图标 / 图表色 / 硬影色源） | 柠黄 `#f7c948` · 薄荷绿 `#6bcb77` · 薰衣草紫 `#a78bfa` · 青绿 `#4ecdc4` · 桃粉 `#ffb5a7` · 灰紫 `#7c6f83` · 柔粉紫 `#e879f9` · 天蓝 `#89cff0` · 赭橙 `#b2710c` · 靛蓝 `#7a8fe2` · 紫 `#c050d0` |

## 类别目录

| 类别 | 目录 | 收录的样式 |
| --- | --- | --- |
| 卡片 | [`references/cards/`](references/cards/) | [钉板卡](references/cards/app-card.md) · [撕纸卡](references/cards/sketch-card.md) · [指标卡](references/cards/kpi-card.md) · [折角分栏卡](references/cards/part-card.md) · [扁平信息卡](references/cards/flat-info-card.md) · [胶带日志卡](references/cards/log-card.md) · [颜料片卡](references/cards/identity-card.md) · [胶带便签卡](references/cards/tape-note-card.md) · [大框表单卡](references/cards/form-card.md) · [错误内容块](references/cards/error-block.md) |
| 按键 | [`references/buttons/`](references/buttons/) | [EP 按钮](references/buttons/el-button.md) · [DoodleBtn](references/buttons/doodle-button.md) · [确认按钮](references/buttons/confirm-button.md) · [手稿按钮](references/buttons/sketched-button.md) · [卡片动作键](references/buttons/card-action-button.md) · [便签动作键](references/buttons/note-action-button.md) · [退出键](references/buttons/logout-button.md) |
| 文本框 | [`references/text-inputs/`](references/text-inputs/) | [输入框](references/text-inputs/text-input.md) · [手稿输入](references/text-inputs/sketched-input.md) |
| 下拉框 | [`references/selects/`](references/selects/) | [选择器](references/selects/select.md) · [级联选择](references/selects/cascader.md) |
| 开关 | [`references/toggles/`](references/toggles/) | [开关](references/toggles/switch.md) · [分段控件](references/toggles/segmented-control.md) |
| 表格 | [`references/tables/`](references/tables/) | [表格](references/tables/el-table.md) · [表纸](references/tables/table-sheet.md) · [分页](references/tables/pagination.md) |
| 弹窗 | [`references/dialogs/`](references/dialogs/) | [弹窗 / 抽屉](references/dialogs/dialog.md) · [表单弹窗](references/dialogs/form-dialog.md) · [确认框](references/dialogs/confirm-message-box.md) |
| 标签 | [`references/tags/`](references/tags/) | [标签](references/tags/tag.md) |
| 状态 | [`references/states/`](references/states/) | [加载骨架](references/states/loading-skeleton.md) · [失败态](references/states/error-state.md) · [空态](references/states/empty-state.md) · [消息条](references/states/toast-message.md) |
| 布局 | [`references/layout/`](references/layout/) | [页头](references/layout/page-header.md) · [面包屑](references/layout/breadcrumbs.md) · [侧栏](references/layout/sidebar.md) · [分区](references/layout/section.md) · [页签](references/layout/tabs.md) · [虚线面板](references/layout/dashed-panel.md) |
| 装饰 | [`references/decorative/`](references/decorative/) | [纸面涂鸦](references/decorative/paper-doodles.md) · [微倾](references/decorative/tilt.md) · [图钉与胶带](references/decorative/pin-tape.md) |

## 三条通用约定

1. **微倾**：卡片网格按序号轮转 `-0.8° / 0.6° / -0.3°`，hover 回正并抬起 `1–2px`、阴影加一档；不要全部 `0deg`（机制见 [微倾](references/decorative/tilt.md)）。
2. **虚线是特定皮肤的**：只属于颜料片卡、胶带日志卡、胶带便签卡、虚线面板、分区虚线、手稿控件六种；其余控件一律实线。运营后台（`/ops/users`、`/ops/model-configs`）的工具条键、行内操作键、翻页图标键与抽屉动作键归入**手稿控件**一类——它们靠 `.sketch-kit` 作用域取得虚线，MUST NOT 由模块 CSS 自写 `dashed`。
3. **三态**：加载用骨架、失败用错误态、空用空态（见 `references/states/`），加载期间不渲染空态。
