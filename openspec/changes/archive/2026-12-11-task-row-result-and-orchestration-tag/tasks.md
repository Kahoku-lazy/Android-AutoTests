## 1. 常量层

- [x] 1.1 `constants.ts` 新增 `taskResultVisual(status)` 四档判定（success / failed / spin / text）与 `taskResultGlyph`
- [x] 1.2 `frontend/tests/task-list/p0/task-kind-label.spec.ts` 补判定用例：成功 ✅、失败 ❌、执行中/暂停 spin、取消/中断/待执行 text（60 passed）

## 2. 表格

- [x] 2.1 `TaskBoard.vue`：「结果」列替换原「执行状态」，按 `taskResultVisual` 渲染符号或文字，带 `role="img"` + `aria-label` + 悬停提示；实测 ✅ 的 `aria-label` 为「任务成功」
- [x] 2.2 恢复「编排」列（紧跟工作流）：`ControlChip` 标签 + `orchestrationLabel` 文案 + 悬停给官方键；实测表头含「编排」，单元格为 `SOP` 标签
- [x] 2.3 动效圆圈样式（18px、2px 描边、顶弧蓝色、1.4s 与 SkeletonCard 同节奏）+ `prefers-reduced-motion` 降级

## 3. 回归

- [x] 3.1 `npm run test`（task-list）：60 passed
- [x] 3.2 `npm run typecheck`、`npm run lint:styles`（批 4 / 批 8）、eslint、prettier 通过
- [x] 3.3 真实页面：表头 11 列为「编号 工作流 编排 用例 结果 设备 创建人 创建 耗时 平台费用 操作」；✅ 与 SOP 标签按预期渲染；动效圈样式实测 18px/顶弧 rgb(70,96,198)
- [x] 3.4 `python -m run check` 34/34
