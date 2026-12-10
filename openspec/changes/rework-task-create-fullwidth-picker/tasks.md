## 1. 布局

- [x] 1.1 `TaskCreateDialog.vue`：删掉 `task-create__grid` / `aside` / 摘要卡，`v-else` 分支直接渲染 `CasePicker`；验证：弹窗里不再出现「本次选用例」，选择器宽 894px == 弹窗体宽 894px
- [x] 1.2 `TaskCreateDialog.style.css`：删 `.task-create__grid` / `__side` / `__main` / `__summary*` 与对应媒体查询项（净删 64 行，无其它改动）
- [x] 1.3 `CasePicker.style.css`：列表与项目栏 `max-height` 由 `--px-320` 提到 `--px-420`；实测两者均为 420px

## 2. 清理

- [x] 2.1 `helpers/case-picker.ts`：删 `summarizePicked` / `findCase` / `PickedSummary` / `SUMMARY_NAME_LIMIT`
- [x] 2.2 `tests/task-list/p0/case-picker.spec.ts`：删摘要三段用例；`task-create-dialog.spec.ts` 的摘要文案断言改为断言「不出现本次选用例」

## 3. 回归

- [x] 3.1 `npm run test`（task-list）：57 passed
- [x] 3.2 `npm run typecheck`、`npm run lint:styles`（批 8）、prettier 通过
- [x] 3.3 真实页面 1440px：第一层工作流 + 设备，第二层选择器整行铺开，已选计数仍在面板头与底部
- [x] 3.4 `python -m run check` 34/34
