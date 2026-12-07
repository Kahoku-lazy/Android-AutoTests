## Why

全站表格外观已经分化：9 个模块共用 1 个 `AppTable`，却各自用 `:deep()` 覆写表头与单元格，形成 6 套近似皮肤，其中 `bug-manager` 与 `report-generator` 的两段逐行几乎相同。需求方选定 `ops-console`（`/ops/model-configs` 与 `/ops/users` 共用的 `table.style.css`）的平面白底皮肤作为全站目标外观。

同一轮里需求方还指出 BUG 概览的四张指标卡：纸色底 + 三阶硬影太重，要求改成白色底、阴影收小。

一次性改 9 个模块风险过高：字号档与表纸硬影都要重算行高列宽。因此先做**单页试点**，把 ops 皮肤抽成共享 `skin="flat"`，只在 `bug-manager` 落地，验证后再推全站。

## What Changes

- 新增共享表格皮肤 `skin="flat"`（`AppTable` 新 prop，默认 `paper` 保持现状）：令牌 `--comp-table-flat-*` + `workbench-theme.css` 规则。
- 新增共享指标卡皮肤 `skin="flat"`（`KpiCard` 新 prop，默认 `paper` 保持现状）：白底 + 单阶 `3px` 小影，令牌 `--comp-kpi-flat-*`。
- `bug-manager` 切到 `skin="flat"`：表格删 7 段 `el-table` 覆写，四张指标卡改白底小影。
- 其余 8 个模块零改动：不传 `skin` 即维持 `paper`，渲染结果与改动前逐像素一致。
- 设计文档登记 flat 变体：`doodle-craft/tables/el-table.md`、`table-sheet.md`、`cards/kpi-card.md`。

## 关联文档

无 PRD 需求编号：本变更为纯视觉皮肤试点，不改变任何交互、数据或接口行为；故 `.openspec.yaml` 置 `skip_specs: true`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无 —— 纯视觉皮肤，零需求级行为变化）

## Impact

- 新增：`--comp-table-flat-*` 令牌 10 条、`--comp-kpi-flat-*` 令牌 5 条（`shared/styles/tokens.css`）；`AppTable` / `KpiCard` 的 `skin` prop；`workbench-theme.css` 的 flat 表格规则块；`KpiCard.vue` 的 flat 卡规则。
- 修改：`modules/bug-manager/index.vue`（表格与四张卡传 `skin`）、`modules/bug-manager/index.style.css`（删表头/单元格覆写）、`modules/bug-manager/constants.ts`（两列加宽）。
- 不改：其余 8 个模块、两个组件的默认值、控件池、任何页面文案与数据。
- 验证：`npm run lint:styles`、`npm run typecheck`、`npx vitest run tests/bug-manager`、`/bugs` 1440 截图与 `/ops/model-configs` 对比。
