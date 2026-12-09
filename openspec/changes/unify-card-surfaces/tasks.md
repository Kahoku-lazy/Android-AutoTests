## 1. P0 · 表面与布局

- [x] 1.1 `cards.css` 新增 `.surface` + `--dashed` / `--sketch` / `--flat`，验证：`lint:styles` 通过
- [x] 1.2 新增 `.card--center` / `--peer` / `--info` / `--step`，只写 flex/gap/padding/position
- [x] 1.3 `AssistantCard.vue` 的 assistant / sop 改用 `.surface` + 布局修饰，删除表面几何
- [x] 1.4 `DashboardView.style.css` 的 `tape-card` 改用 `.surface--dashed.card--info`
- [x] 1.5 `StepCard.vue` 的 `rv-card` 改用 `.surface--sketch.card--step`

## 2. P1 · 网格

- [x] 2.1 `cards.css` 新增 `.card-grid` + `--five` / `--auto`
- [x] 2.2 `ai-cards` 改用 `.card-grid.card-grid--five`，删除列定义
- [x] 2.3 `ks-report__cards` 改用 `.card-grid.card-grid--auto`，删除列定义

## 3. P2 · 验收

- [x] 3.1 看板增加表面与布局样例
- [x] 3.2 `npx vue-tsc --noEmit`、`npm run lint:styles`、`npm test`、`npm run build` 全绿
- [x] 3.3 浏览器验收：仪表盘 / 助手配置 / 控件看板已截图；报告 10 份数据均未渲染 StepCard，rv-card 仅单测覆盖
