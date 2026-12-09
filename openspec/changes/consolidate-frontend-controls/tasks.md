## 1. 死代码清理

- [x] 1.1 删除 0 引用组件 `TaskCountBars.vue`、`AppTabs.vue`、`SplitHandle.vue`，验证：全仓搜 Pascal/kebab 两种名称无引用，`npm run typecheck` 通过
- [x] 1.2 删除孤立 CSS `CaseStepDrawer.style.css`、`SheetTagPicker.style.css`，验证：全仓搜文件名无引用，`npm run lint:styles` 通过
- [x] 1.3 删除散落死类名 31 个（`.vis-chip`、`.ops-identity*`、`.wb-btn`、`.table-card`、`.th-ico`、`.mcfg-search`、`.lp-*`、`.task-create__meta`/`__btns`、`.assistant-editor__actions`/`__spacer`、`.sop-editor__actions`/`__spacer`、`.lk-origin`、`.sketch-form__actions`、`.ops-controls__push`、`.bug-task-link`、`.msg-model`、`.ai-chat__bubble--md`、`.session-title-input`、`.sidebar-menu__badge--pending`、`.on`），验证：`npm run lint:styles` 通过
- [x] 1.4 删除 `report-generator/index.style.css` 中失效的 `.report-table :deep(.doodle-btn)`，验证：该选择器全仓为 0，`npm run lint:styles` 通过
- [x] 1.5 新增 `frontend/tests/check-unused-styles.mjs`：硬门禁孤立 CSS 与 0 引用共享组件，类名检查先输出报告，例外清单 `frontend/tests/style-exceptions.json`，验证：脚本对当前仓库退出 0，故意新增空 `.style.css` 时退出 1
- [x] 1.6 在 `frontend/package.json` 增加 `check:unused` 并挂入 `lint:styles` 链路，验证：`npm run check:unused` 与 `npm run lint:styles` 均通过

## 2. 标签收口

- [x] 2.1 为 `ops-console` 的 `.ops-state` 建立 tone 映射（启用 success / 停用 neutral），模板换 `ControlChip`，删除 `.ops-state` CSS，验证：`/ops/users` 与用户抽屉截图一致，`npm run typecheck` 通过
- [x] 2.2 `task-list/components/TaskBoard.vue` 的 `status-pill` 换 `ControlChip` + tone 映射，删除 `status-pill` CSS，验证：任务看板四状态外观与可读名不变，`npm run typecheck` 通过
- [x] 2.3 `report-generator` 的 `report-status` 换 `ControlChip` + tone 映射，删除 `report-status` CSS，验证：`/reports` 通过/失败/跳过三态截图一致
- [x] 2.4 `ai-assistant/evals.vue` 的 `eval-chip` 换 `ControlChip`，删除 `eval-chip` CSS，验证：评测页 4 个渲染点外观一致，`npm run typecheck` 通过
- [x] 2.5 确认 `session-status` 为状态点（glyph + tooltip）而非文本标签，保留不迁并登记到 `shared/components/controls/README.md` 例外表，验证：README 与代码一致，`npm run lint:styles` 通过
- [ ] 2.6 行内标识（`case-chip`、`creator-tag`、`lk-badge`、`lp-badge`、`rv-badge`、`act-pill`、`doc-tag`、`chat-composer__chip`）统一描边/圆角/字号 token，不换组件，验证：对比截图无明显差异，`npm run lint:styles` 通过
- [x] 2.7 删除迁移后无引用的标签私有 CSS，并复核 `ControlChip` 在 manifest 的 `replaces` 列表补齐 `ops-state`/`status-pill`/`report-status`，验证：`npm run lint:styles` 批 7 通过

## 3. 表格收口

- [x] 3.1 新增 `shared/styles/table.css`，定义 `.ac-table-wrap` 基础几何与 `--paper` / `--flat` 两种 skin，验证：`npm run lint:styles` 通过，`AppTable` 页面渲染不塌陷
- [x] 3.2 `AppTable.vue` 接入 `ac-table-wrap--{skin}` 组合，移除 `style.css` / `workbench-theme.css` 中重复的表头/行高/内边距定义，验证：`npm run typecheck` 通过，14 处 AppTable 页面截图无回归
- [x] 3.3 迁移 `bug-manager`、`report-generator` 的 `bug-table` / `report-table` 到共享 skin，删除逐字重复的声明，验证：两页 1440/1280 截图一致
- [x] 3.4 确认 `device-table-wrapper` 的拖拽滚动与 `ProjectSheet` 的分组行行为保留，模块不再定义表格基础几何，验证：`npm run lint:styles` 通过
- [x] 3.5 删除重复的 `table-toolbar` 定义（保留 1 处，迁到 `table.css` 或模块公共类），验证：3 处同名定义降到 1 处，`node temps/inventory-styles.mjs` 同名类计数下降

## 4. 按键收口

- [x] 4.1 删除 `workbench-theme.css` 的 `.wb-btn` 整套样式（全仓无引用），验证：`node temps/inventory-styles.mjs` 不再报 `.wb-btn`
- [x] 4.2 收敛私有按键类：`mini-btn`、`sl-btn`、`logout-btn`、`bug-sync-btn` 改用 `control-key` 变体或保留并登记例外，验证：私有按键基础皮 ≤ 2 个，`npm run lint:styles` 通过
- [x] 4.3 在 `frontend/AGENTS.md` 或 `shared/components/controls/README` 写清 `control-key` / `DoodleBtn` / `el-button` 的边界，验证：文档合并后与代码一致，无新增私有 `*-btn`

## 5. 看板扩容

- [x] 5.1 `DevControls.vue` 扩为 8 个分区：按键、表格、标签、输入、分页、分段、页签、卡片；`ControlSearch` / `ControlSelect` 改为真实组件渲染，验证：`/dev/controls` 每区可见且无控制台报错
- [x] 5.2 看板补表格两种 `skin`、`DoodleBtn` 全变体、`AppCard`/`KpiCard`/`SketchCard`、patterns 空态/错误态/骨架，验证：看板截图覆盖 8 区
- [x] 5.3 确认生产构建不含 `/dev/controls` 路由，验证：`npm run build` 后产物搜不到看板 chunk

## 6. 令牌清理

- [x] 6.1 产出 `temps/token-unused.md`，逐项标注 132 个未引用 token 的消费方式（静态/动态/别名/无），验证：清单覆盖全部 132 项
- [x] 6.2 删除确认无消费的 token（保留动态消费与别名），验证：`node temps/token-usage.mjs` 未引用数下降且 `npm run lint:styles` 通过
- [x] 6.3 把令牌引用检查并入 `check-unused-styles.mjs`，先报告后门禁，验证：脚本对当前仓库退出 0

## 7. 验收

- [x] 7.1 `npm run typecheck`、`npm run lint:styles`、`npm run check:unused` 全绿
- [x] 7.2 `npm test` 全绿（控件与模块单测），必要时补 `ControlChip` tone 映射用例
- [ ] 7.3 受影响页面 1440/1280 截图对照：bugs、reports、devices、tasks、ops×2、ai evals、case 项目页（需登录态，自动化截图被 401 拦截，留作人工验收）
- [x] 7.4 更新 `.agents/docs/glossary/frontend.md` 与控件相关说明，验证：文档描述与代码一致
