## Why

运营后台账号抽屉需要「权限 / 状态」这类小标签比正文更小一档，但平台字号刻度只有 16 / 18 / 20 / 24，且门禁把 `font-size` 下限钉在 16px（`check-style-gates.mjs` 的 `FONT_FLOOR = 16`）。当前只能靠收窄内距来做"小"，视觉上仍与正文同大。补一个 14px 刻度并把下限下调到 14，让"小标签"有合法的一档可落。

## What Changes

- 主 token 新增字号规格 `--font-size-14: 14px` 与档位别名 `--app-size-14`（与既有 `--font-size-18` / `--app-size-18` 同构）。
- **BREAKING**（门禁口径）：`frontend/tests/check-style-gates.mjs` 的 `FONT_FLOOR` 由 16 下调到 14；批 1 的失败提示改为建议 `--app-size-14`。14px 成为全站合法最小档，13px 及以下仍失败。
- `frontend-l0-design-tokens` 规范同步：文本字号下限由 16px 改为 14px，并登记 14 这一档。
- 运营账号抽屉的权限 / 状态标签改用 `--app-size-14`。

## 关联文档

无 PRD 编号。需求入口为 2026-12-03 会话结论（运营后台抽屉的小标签尺寸）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `frontend-l0-design-tokens`: 「Module styles consume registered design tokens」要求中的文本字号下限由 16px 改为 14px，并登记 `--app-size-14` 档位。

## Impact

- 前端令牌：`frontend/src/shared/styles/tokens.css`（新增两行）
- 前端门禁：`frontend/tests/check-style-gates.mjs`（`FONT_FLOOR` 常量与提示文案）
- 前端页面：`frontend/src/modules/ops-console/components/OpsUserDrawer.vue`（chip 字号）
- 文档：`.agents/lint/frontend-style.md`（下限说明）
- 不涉及后端、接口与数据结构；不改变任何既有字号取值（16/18/20/24 全部保留）
