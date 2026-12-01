## 1. 根节点字体

- [x] 1.1 `DashboardView.style.css` 顶部新增 `.dashboard-workbench { font-family: var(--app-font-card); --el-font-family: var(--app-font-card); }`；验证：`npm run lint:styles` 通过且不报裸字体值。
- [x] 1.2 保留 `WorkbenchHeader` 的 `.brand-title`（`--app-font-brand`）不动；验证：diff 不含 `shared/components/WorkbenchHeader.vue`。

## 2. 显式声明 display 的标题

- [x] 2.1 `DashboardView.style.css` 的 `.chapter-title`：`--app-font-display` → `--app-font-card-title`；验证：文件内不再出现 `app-font-display`。
- [x] 2.2 `ActivityTimeline.vue` 的 `.timeline__title`：同样改为 `--app-font-card-title`；验证：该组件内不再出现 `app-font-display`。

## 3. 门禁

- [x] 3.1 样式与静态检查；验证：`npm run lint:styles` + `npm run lint`（改动文件 0 error）+ `npm run typecheck` 通过。
- [x] 3.2 单测回归；验证：`npm test` 全绿。
- [x] 3.3 规格校验；验证：`openspec validate dashboard-card-font --strict` 通过。
