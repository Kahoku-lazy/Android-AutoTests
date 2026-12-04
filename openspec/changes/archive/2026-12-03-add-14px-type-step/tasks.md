## 1. 令牌与门禁

- [x] 1.1 `tokens.css` 新增 `--font-size-14: 14px` 与 `--app-size-14: var(--font-size-14)`，与 18 档同构且不重复声明（验证：`grep -c -- '--font-size-14' tokens.css` 为 1；`lint:styles` 批 2/3 通过）
- [x] 1.2 `frontend/tests/check-style-gates.mjs` 的 `FONT_FLOOR` 由 16 改为 14，批 1 失败提示改为建议 `--app-size-14`（验证：`node tests/check-style-gates.mjs` 输出「批 1 通过：无 font-size < 14px 的硬编码」）
- [x] 1.3 文档同步：`.agents/lint/frontend-style.md` 的下限说明由 16px 改为 14px（验证：文档中出现「不低于 14px（`--app-size-14` 是最小档）」）

## 2. 消费点

- [x] 2.1 运营账号抽屉的权限 / 状态标签改用 `var(--app-size-14)`（表格内的 chip 仍为 16px，MUST NOT 降档）（验证：`OpsUserDrawer.vue` 两个 chip 的 `font-size` 命中 14；`vitest run tests/ops-console` 35 通过）
- [x] 2.2 全量门禁：`cd frontend && npm run lint:styles && npm run lint:lines && npx vue-tsc --noEmit && npx vitest run tests/ops-console`（验证：命令输出全绿）
