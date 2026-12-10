## 1. 删列

- [x] 1.1 `constants.ts` 去掉 `outcome` 列与只服务该列的 `sopStatusLabel` / `sopStatusTone`，验证：`rg "outcome|sopStatus" frontend/src/modules/report-generator` 为空
- [x] 1.2 `index.vue` 去掉 `#cell-outcome` 模板、`outcomeText` / `ControlChip` / `sopStatus*` 相关 import，验证：`npx vue-tsc --noEmit` 通过
- [x] 1.3 `helpers/report-row.ts` 去掉 `outcomeText`
- [x] 1.4 `index.style.css` 去掉 `.report-outcome` 与 `.report-status-cell`

## 2. 用例与门禁

- [x] 2.1 `frontend/tests/report-generator/p0/constants.spec.ts` 的列断言改为五列，删 `sopStatus*` 用例
- [x] 2.2 `frontend/tests/report-generator/p0/report-row.spec.ts` 删 `outcomeText` 断言与 import
- [x] 2.3 `npx vitest run tests/report-generator` 全绿
- [x] 2.4 `python -m run check` 全绿

## 3. 收口

- [x] 3.1 `rework-ai-task-zone-workbench` 提案里「列与打开方式不变」改为以本变更为准
- [x] 3.2 归档本变更，`report-ai-task-list` 新增需求进入主规格
