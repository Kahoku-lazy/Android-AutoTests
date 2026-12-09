## Why

标签已累积 1 个 `ControlChip` + 20 个私有 chip/badge/tag/pill，表格有 paper/flat/模块自定义 3 种皮肤。需求方确认按「3+4 色」收敛：标签两种形态、表格一种皮肤，并把附件、装饰、计数、状态点拆成非标签原子。

## What Changes

- **BREAKING** `ControlChip` 增加 `variant: "type" | "status"`；类型 3 色（蓝/琥珀/墨），状态 4 色（蓝/绿/琥珀/红，另复用墨作中性）。
- 20 个私有标签类全部迁移或删除；`act-pill` 改为小号普通按键。
- 新增 4 个非标签原子：`AttachmentChip`、`SectionTag`、`CountBadge`、`StatusDot`。
- 表格统一为 flat 单皮肤，`AppTable` 默认 `skin="flat"`，paper 退场。
- 门禁：模块内禁止新增 `-(chip|badge|tag|pill)` 类；标签组合必须在 manifest 登记。
- 看板 `/dev/controls` 展示 2 形态 × 3/4 色 + 4 原子 + 表格单皮肤。

## 关联文档

无关联 PRD。由 2026-12-08 方案评审结论驱动，色板与形态见 `temps/control-visual-proposal.html`。

## Capabilities

### New Capabilities

- `frontend-tags-tables`: 标签两形态与 3+4 色板、非标签原子、表格单皮肤及对应门禁。

### Modified Capabilities

无。

## Impact

- `shared/components/controls/ControlChip.vue`、`shared/styles/controls.css`、`shared/styles/table.css`、`shared/components/AppTable.vue`。
- 8 个模块的标签调用点与 14 处表格；`tests/controls.manifest.json`、`check-style-gates.mjs`、`check-unused-styles.mjs`。
- 新增 `shared/components/atoms/` 4 个原子与单测。
- 不改接口、路由、业务数据。
