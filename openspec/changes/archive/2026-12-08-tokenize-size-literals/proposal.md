## Why

素材库落地后，软口径字面量还剩 327 处（门禁 332），其中**尺寸 246 处，占 74%**：width 80、height 81、min-height 43。素材库已有 32 个尺寸值原子，只差 27 个就能把 228 处纯 px 全部收口；`style.css` 另有 51 处裸 px。这是当前性价比最高的一刀。

## What Changes

- 素材库补 **27 个 `--px-*`**：5、9、22、40、46、56、62、64、72、88、116、120、130、142、148、168、180、240、260、292、300、340、360、420、560、680、1120。
- 消费样式的 **228 处纯 px 尺寸**与函数内 px 段替换为 `var(--px-*)`；纯 `%` / `vh` / `vw` / `fr` 保持原样。
- `style.css` 的 **51 处裸 px** 同批替换（50 处描边/图标/最小高/阴影偏移，1 处 `@media` 断点例外）。
- 门禁：批 8 放行结构性尺寸；批 6d 纳入 `style.css`；基线由 **332 降到 65**（尺寸归零），并加负向用例。
- 不做语义尺寸角色层（后置）、不改 TS 常量与模板内联 `style`。

## 关联文档

无关联 PRD。来源：2026-12-08 C 档尺寸方案与复审计报告。

## Capabilities

### New Capabilities

- `frontend-size-tokens`: 尺寸数据的落点、`--px-*` 消费约束、结构性尺寸例外与门禁基线。

### Modified Capabilities

无。

## Impact

- `frontend/src/shared/styles/visual-materials.css`（+27 原子）、`frontend/src/style.css`、约 60 个 `.vue` / `.css` 的尺寸声明、`frontend/tests/check-style-gates.mjs`、`frontend/tests/style-literal-baseline.json`、`.agents/lint/frontend-style.md`。
- 不改 `--app-*` / `--comp-*` 名字，不改组件结构、接口、后端；等值替换，视觉零变化。
