## 背景

弹窗与表格的按键都走共享皮肤 `control-key`：几何来自 `--comp-control-*`，色只有「默认」与「危险」两档。这次要给行内加两档语义色，同时把三列删掉、把创建时间拆两行。

## D1 语义色进共享契约，不进模块

`frontend-controls-consolidation` 的场景里已经写着「主操作键用 `control-key--primary`」，但样式与清单一直没实现这一档——列表页要用主操作色只能自造私有类，恰好被同一个 spec 禁止。

做法：在 `tokens.css` 的 `--comp-control-*` 组里补两档色，`controls.css` 加 `--primary` / `--success` 两个修饰类，`tests/controls.manifest.json` 登记变体，`/dev/controls` 看板补两个示例。

色值只用平台既有彩笔：蓝 `--color-blue-53-s53-fill-ui`、绿 `--color-green-33-s46-fill-ui`（状态胶囊的 running / success 档用的就是这两支），不新增视觉字面量。三档都只改描边、前景与悬浮底色，几何留给基类。

- 备选（否决）：在 `TaskBoard.vue` 里加 `.task-action--primary` 私有类。否决理由：正是控制条清单要拦的私有皮肤。

## D2 操作列改图标键

`control-key--icon` 已是 30×30 的方键，`control-key__icon` 给到 17px 图标尺寸；图标用内联 SVG（与 ops-console 行内键同一写法），每个键带 `aria-label` 与 `AppTooltip`，门禁「图标键必须可读名」自动覆盖。

操作列内层加 `.task-actions`：`inline-flex` + `gap: --app-space-sm` + 居中，行高由 30px 键决定，两键之间自然留缝。「关闭」仍是危险档文字键，只在运行中出现，与两个图标键不会同屏。

## D3 创建时间拆两行

时间串来自接口 `str(task.created_at)`，形如 `2026-12-10 15:55:42.666033`。在 `helpers/task-card.ts` 加 `taskCreatedDate` / `taskCreatedTime`：按第一个空格拆日期与时分秒，时刻截到秒；空值返回「—」。单元格用两行 flex 竖排，下行用次级文字色与 xs 字号。

- 备选（否决）：前端按本地时区重新格式化。否决理由：接口给的就是服务端本地时间，重新解析会让同一行在不同机器上显示不同时刻。

## D4 删三列

从 `COLUMNS` 去掉 `orchestration`、`kind`、`attachment`，同时删掉对应的 `#cell-*` 槽位和随之无用的 `orchestrationLabel` / `workflowKindLabel` 引入。接口与模型不动，报告页与 BUG 单仍按冻结值展示。

## 风险

- [图标键语义不被理解] → 两个键都有悬浮提示与 aria-label，且语义色与文案一致（蓝=重跑、绿=查看）。
- [删列后表格变窄] → 剩余 10 列仍按 `minWidth` 分摊，操作列固定不被裁切。
- [时间拆分影响耗时列] → 耗时列仍用 `formatTaskDuration`，与创建列互不影响。
- [控制条清单硬门禁] → 新增类与变体必须同时出现在 `controls.css` 与 `controls.manifest.json`，本变更一并提交。
