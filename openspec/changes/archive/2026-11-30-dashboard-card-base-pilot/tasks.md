## 1. 基座

- [x] 1.1 在 `tokens.css` 增加 `--comp-card-bg` / `--comp-card-border` / `--comp-card-radius` / `--comp-card-shadow` / `--comp-card-accent`，验证 `npm run lint:styles` 通过。
- [x] 1.2 新增 `shared/styles/cards.css` 的 `.d-card` 与 `.d-card--accent`，验证样式门禁通过。
- [x] 1.3 在 `main.ts` 导入 `cards.css`，验证 `npm run typecheck` 通过。

## 2. KpiCard 接入

- [x] 2.1 `KpiCard` 根节点加 `d-card d-card--accent`，用 `--card-*` 覆盖基座变量，移除重复的背景/描边/圆角/阴影/transform 声明，验证 `KpiCard.spec.ts` 通过。
- [x] 2.2 补 `d-card` 类名断言，验证 `npm test -- KpiCard` 通过（6 tests）。

## 3. 仪表盘验证

- [x] 3.1 跑 `npm test -- dashboard`，验证概览卡与 StatsCard 用例通过（9 files / 73 tests）。
- [x] 3.2 跑 `npm run lint:styles` 与 `npm run typecheck`，验证无新增违规。
