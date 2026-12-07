## 1. 令牌与共享皮肤

- [x] 1.1 `shared/styles/tokens.css` 新增 `--comp-table-flat-*`（表纸底/影、表头下框/字重/字号、单元格字号/padding、行下框、hover 混色档）。
- [x] 1.2 `workbench-theme.css` 新增 `.ac-table-wrap--flat` 规则块，全部用 `var()`，不写字面量颜色。
- [x] 1.3 `shared/styles/tokens.css` 新增 `--comp-kpi-flat-*`（白底、单阶影偏移、混色档、hover 偏移）。

## 2. 组件入口

- [x] 2.1 `AppTable.vue` 新增 `skin?: "paper" | "flat"`，默认 `paper`；只加修饰类，不改 DOM 结构、插槽与 `$attrs` 透传。
- [x] 2.2 默认 `paper` 下输出与改动前一致（`sketch-sheet` 仍在 `accent` 时挂上，`skin` 缺省时不追加修饰类）。
- [x] 2.3 `KpiCard.vue` 新增 `skin?: "paper" | "flat"`，默认 `paper`；flat 时卡底转白、三阶影压成单阶 `3px`。

## 3. BUG 页试点

- [x] 3.1 `modules/bug-manager/index.vue` 的 `AppTable` 传 `skin="flat"`。
- [x] 3.2 `modules/bug-manager/index.style.css` 删除与 flat 冲突的 `el-table` 覆写（表头 2.5px/字重/大写/间距、透明底、hover 墨 6%、单元格 `16px` padding），保留 `cursor: pointer`、`.bug-title`、`.th-ico`。
- [x] 3.3 删除该页重复的 `.sketch-sheet { box-shadow: none }`（flat 已关影）。
- [x] 3.4 按 D6 加宽 `关联任务`（156→176）与 `状态`（124→140）两列，消除 20px 表头截断。
- [x] 3.5 四张 `KpiCard` 传 `skin="flat"`。

## 4. 文档与验证

- [x] 4.1 `doodle-craft/references/tables/el-table.md` 增加「flat 平面白底（试点）」小节；`table-sheet.md` 的变体列表补 flat 一条。
- [x] 4.2 `doodle-craft/references/cards/kpi-card.md` 增加「flat 白底小影」变体表。
- [x] 4.3 `npm run lint:styles`、`npm run typecheck`、`npx vitest run tests/bug-manager` 通过；`/bugs` 1440 截图与 `/ops/model-configs` 对比表头口径一致。
- [ ] 4.4 全站推广（另开变更）：裁决字号档 16/20 与 20/16 谁为准，再按模块逐个切 `skin="flat"`（表格 + 指标卡）。

## 验证结果

| 项 | 结果 |
| --- | --- |
| `npm run lint:styles` | 通过（批 1–7 全绿，令牌层外字面量 0） |
| `npm run typecheck` | 通过（无输出） |
| `npx vitest run tests/bug-manager` | 6 文件 / 24 用例全过 |
| `/bugs` 表格计算样式 | th `20px/600/13px 12px/1px ink14%/center/白`；td `16px/13px 12px/1px ink8%/白`；表纸白底无影 |
| `/ops/model-configs` 计算样式 | 同上逐项一致 |
| `/reports` 回归 | th `16px/700/12px 16px/2px ink`；td `20px/16px` —— 纸面皮肤未受影响 |
| 表头溢出 | 6 列表头 `scrollWidth === cellWidth`，无截断 |
