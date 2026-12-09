## 1. FilterTabs

- [x] 1.1 增加 `variant="boxed"` 样式与 `accent` 属性，验证：`vue-tsc` 通过
- [x] 1.2 补单测覆盖 default / solid / boxed 与 accent 注入，验证：`npm test` 通过

## 2. 迁移

- [x] 2.1 知识库改用 `FilterTabs variant="boxed" accent="var(--c-case)"`，删除 `KsPanelTabs.vue`
- [x] 2.2 串口日志改用 `FilterTabs variant="boxed" accent="var(--c-dashboard)"`，删除 `SerialLogTabs.vue`
- [x] 2.3 更新串口页测试的 stub 与选择器

## 3. 验收

- [x] 3.1 看板增加 default / solid / boxed 三个页签样例
- [x] 3.2 全仓无 `ks-tabs` / `ks-tab` / `sl-tabs` / `sl-tab`
- [x] 3.3 `vue-tsc`、`lint:styles`、`npm test`、`build` 全绿
- [x] 3.4 浏览器截图：知识库、串口日志、报告查看器
