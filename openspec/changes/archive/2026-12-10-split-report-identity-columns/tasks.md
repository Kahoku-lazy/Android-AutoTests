## 1. 拆列与列宽

- [x] 1.1 `TABLE_COLUMNS` 拆成「AI助手」「用例」两列，并让五列都用 `minWidth` 分摊剩余宽度（操作列保持 132px）
- [x] 1.2 `helpers/report-row.ts` 用 `assistantLabel` / `caseLabel` 替换 `identityTitle` / `identitySub`
- [x] 1.3 `index.vue` 的 `#cell-identity` 拆成 `#cell-assistant` 与 `#cell-case`，样式去掉 `.report-identity*`
- [x] 1.4 验证：`npx vue-tsc --noEmit` 通过；1440 宽下五列铺满、无单列留白

## 2. 单一跳转入口

- [x] 2.1 移除 `@row-click`、`onRowClick` 与行级 `ac-table-wrap--clickable`
- [x] 2.2 验证：点击行内任意非按钮区域不跳转；点「查看报告」仍打开报告

## 3. 用例与门禁

- [x] 3.1 `constants.spec.ts` 列断言改为六列；`report-row.spec.ts` 改为断言两列的取值与回退
- [x] 3.2 `npx vitest run tests/report-generator`、`npx eslint src/modules/report-generator`、prettier 全绿
- [x] 3.3 受影响门禁全绿后归档，三条 MODIFIED 需求进入主规格
