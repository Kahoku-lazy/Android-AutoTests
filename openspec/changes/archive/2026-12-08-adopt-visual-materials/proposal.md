## Why

现有令牌层把「数据」和「用途」混在一起：87 个颜色原子按用途/旧编号命名（`--color-lime-97`、`--color-orange-76` 的编号与实测 L/S 不符），模块令牌文件直接写字面量，增删颜色要在多处同步。需要一层**只放具体样式数据、不含业务**的素材库，让「怎么用」回到语义令牌与模块令牌。

## What Changes

- 新增 `frontend/src/shared/styles/visual-materials.css` 作为**唯一数据层**：80 个颜色原子（87 个现有迁移后清理 15 个零消费原子，另含 6 个模块独有 + 2 个阴影 alpha）、75 个 `--px-*` + 4 个 `--rem-*`、4 个 `--deg-*` + 2 个 `--pct-*`、8 个 `--lh-*`、6 个 `--tracking-*`、3 个 `--ms-*`、2 个 `--ease-*`、7 个 `--z-*`、5 个 `--font-weight-*`、5 个 `--font-family-*`，共 201 条。
- `tokens.css` 降为**语义/组件层**：`--app-*` / `--comp-*` / `--c-*` / `--el-*` 名字全部不变，值改为 `var()` 引用素材库；删除 87 个旧颜色原子名。
- 模块令牌与 `tokens/sidebar.css` 只做**用途映射**：颜色与长度值全部引用素材库原子，不再写原始色值/px 字面量。
- 358 处直接 `var(--color-*)` 引用一次性迁移到新名，**不保留旧名别名**；`--app-*` 的 2810 处消费点不动，视觉零变化。
- 门禁：用颜色命名公式替换 `PALETTE` 白名单；新增「素材库是唯一允许原始色/px 字面量的文件」检查；`font-rules` 允许素材库写字体族；批 5 / 批 6c 的数据源改素材库。
- **BREAKING**：颜色原子名变化（源码级），旧名不保留；模块令牌值由「字面量真值」改为「引用素材库原子」。

## 关联文档

无关联 PRD。来源：`.agents/docs/design-material-tokens/appearance-token-naming.md`（六段命名）与其 `tokens.css` 草稿，以及 2026-12-08 令牌复审计。

## Capabilities

### New Capabilities

- `frontend-visual-materials`: 纯数据素材库的落点、命名公式（颜色六段 / 标量按值）、唯一数据源约束与门禁。

### Modified Capabilities

- `frontend-l0-design-tokens`: 「主 token 是唯一登记处」「令牌真值只存在于令牌层」「颜色原子以调色板为准」「模块令牌值写真实值」「Element Plus 覆盖引用主 token」五条随数据层迁移而改写。

## Impact

- 新增：`frontend/src/shared/styles/visual-materials.css`、`openspec` 变更产物。
- 修改：`shared/styles/tokens.css`、`shared/styles/tokens/{ai-assistant,backdrop,bug-manager,case-manager,dashboard,device-pool,ops-console,report-generator,sidebar}.css`、`frontend/src/main.ts`（导入顺序）、`frontend/src/**` 中 358 处颜色引用、`frontend/tests/check-style-gates.mjs`、`frontend/tests/check-font-rules.mjs`、`frontend/tests/token-values.json`、`.agents/lint/frontend-style.md`、`frontend/AGENTS.md`。
- 不变：`--app-*` / `--comp-*` 名字与 2810 处消费点、组件结构、接口、后端。
- 并行变更：`add-frontend-controls-pool` 未实现、也要动 `check-style-gates.mjs`，合并时按段保留。
