## 1. 抽屉身份区

- [x] 1.1 用户名升到 24px（`--app-size-xl`）+ 半粗 + `line-height: tight`（验证：`OpsUserDrawer.vue` 的 `.ops-detail__name` 计算字号 24px、字重 600）
- [x] 1.2 权限 / 状态 chip 改 `var(--app-size-14)`、上下内距 `--ops-chip-pad-y`（验证：两个 chip 计算字号 14px；`lint:styles` 批 1 通过）

## 2. 抽屉动作键

- [x] 2.1 去掉 `.ops-actions` 上的 `sketch-kit`，三键改实线矩形（2px 墨边、`--radius-rect`、16px 常规、静息无影）（验证：量取描边为 solid 2px、圆角 2px）
- [x] 2.2 语义分色：停用=红字红边、重置=白底墨字、设为运营=黄底墨边；hover 变黄、active 撤影、禁用淡灰（验证：逐态截图对照 spec 场景）
- [x] 2.3 门禁：`cd frontend && node tests/check-style-gates.mjs && node tests/check-dashed-whitelist.mjs && npx vue-tsc --noEmit && npx vitest run tests/ops-console`（验证：全绿，35 通过）

## 3. 规范同步

- [x] 3.1 `ops-user-console` 新增「账号详情抽屉的身份区与动作键」要求与 3 个场景（验证：`openspec validate refine-ops-user-drawer` 通过）
