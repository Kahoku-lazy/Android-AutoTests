## 1. 控制条语义色

- [x] 1.1 `tokens.css` 补 `--comp-control-primary-*` / `--comp-control-success-*`，基色取既有彩笔（蓝 `--color-blue-53-s53-fill-ui`、绿 `--color-green-33-s46-fill-ui`）
- [x] 1.2 `controls.css` 加 `control-key--primary` / `--success`，只改描边、前景与悬浮底色
- [x] 1.3 `controls.manifest.json` 登记两个变体；`/dev/controls` 补两档示例；验证：批 7 通过

## 2. 任务行

- [x] 2.1 操作列：重新执行（蓝，刷新型图标）+ 报告（绿，文档型图标），均为 `control-key--icon`，带 `aria-label` 与悬浮提示，间距 `--app-space-sm`；验证：实测 30×30、间距 8px、描边 rgb(70,96,198) / rgb(45,122,49)
- [x] 2.2 创建列两行：`taskCreatedDate` / `taskCreatedTime`，时刻截到秒；验证：`2026-12-10` + `16:00:50`
- [x] 2.3 去掉编排、种类、附件三列（表头与单元格一起删，接口字段保留）；验证：表头剩 10 列，行内 10 个单元格

## 3. 回归

- [x] 3.1 `npm run test`（task-list）57 passed
- [x] 3.2 `npm run typecheck`、`npm run lint:styles`、eslint、prettier 通过
- [x] 3.3 `python -m run check` 34/34
- [x] 3.4 真实页面：1680px 下截图核对表头、两行创建时间、两个图标键与间距
