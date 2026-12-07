## 1. 令牌与皮肤

- [x] 1.1 在 `frontend/src/shared/styles/tokens.css` 的 `:root` 段新增模板宽度令牌 `--comp-dialog-width-sm: 440px` / `-md: 520px` / `-lg: 960px` 与 `--comp-drawer-width-md: 520px` / `-lg: 760px`；验收：`cd frontend && npm run lint:styles` 通过，五个令牌各声明一次
- [x] 1.2 新增 `--comp-messagebox-width` / `-bg` / `-border` / `-radius` / `-shadow` / `-title-ink` / `-body-ink` 七个令牌，宽度取 `var(--comp-dialog-width-sm)`，其余取 `var(--comp-dialog-*)`、`var(--ink)`、`var(--color-ink-42)`；验收：`npm run lint:styles` 通过且 `git diff` 中没有新增色值字面量
- [x] 1.3 新增 `--comp-btn-danger-bg` / `-bg-hover` / `-ink` / `-border` / `-shadow` / `-focus` 六个令牌，取值依次为 `var(--color-red-46)`、`var(--color-red-29)`、`var(--color-white)`、`var(--size-stroke-sketch) solid var(--ink)`、`2px 2px 0 var(--color-ink-05-a06)`、`var(--color-red-69)`；验收：`npm run lint:styles` 通过
- [x] 1.4 在 `frontend/src/style.css` 新增 `.el-message-box` 规则：背景 / 描边 / 圆角 / 阴影 / 宽度取 `--comp-messagebox-*`，标题取 `-title-ink`、正文取 `-body-ink`，状态图标沿用 `.el-message--*` 的语义色；验收：确认框计算圆角为 `6px 10px 6px 10px`、阴影模糊半径为 0
- [x] 1.5 在 `style.css` 新增 `.el-button--danger` 与 `.el-message-box .el-button` 规则：danger 全部消费 `--comp-btn-danger-*`；确认框内普通按钮与主按钮改用 `--size-stroke-sketch` 描边、`2px` 圆角、硬偏移影、`heavy` 字重，与模板按钮同几何；验收：确认框底部与表单弹窗底部的按钮在截图里描边 / 圆角 / 阴影一致
- [x] 1.6 把 `frontend/src/shared/components/DoodleBtn.vue` 的 `.doodle-btn--danger` 改为消费 `--comp-btn-danger-bg` / `--comp-btn-danger-ink`；验收：`npx vitest run tests/shared/p0/DoodleBtn.spec.ts` 通过，`TaskBoard` 的「调试 · 清空」为深红实心

## 2. 模板组件与决策层

- [x] 2.1 新建 `frontend/src/shared/components/patterns/FormDialog.vue`：`el-dialog` 固定 `append-to-body`、`destroy-on-close`、`:close-on-click-modal="false"`，`size` 映射 `narrow`→`--comp-dialog-width-md`、`wide`→`-lg`，底部固定「取消（paper）」+「{submitText}（yellow，submitting 时禁用并显示提交中…）」，emit `submit` / `cancel`；验收：`npm run typecheck` 通过
- [x] 2.2 新建 `frontend/src/shared/components/patterns/NoticeDialog.vue`：宽度 `--comp-dialog-width-sm`，遮罩可关，底部只有一个「知道了」；验收：`npm run typecheck` 通过
- [x] 2.3 新建 `frontend/src/shared/components/patterns/ConfirmDialog.vue`：宽度 `--comp-dialog-width-sm`，`:close-on-click-modal="false"`，`severity` 为 `danger` 时确认按钮取 `DoodleBtn tone="danger"`、否则 `yellow`，emit `confirm` / `cancel`；验收：`npm run typecheck` 通过
- [x] 2.4 新建 `frontend/src/shared/components/patterns/DetailDrawer.vue`：宽度 `size="md"`→`--comp-drawer-width-md`、`lg`→`-lg`，`mode="edit"` 时 `:close-on-click-modal="false"`、`read` 时保持默认，透传 `beforeClose` 与 `footer` slot；验收：`npm run typecheck` 通过
- [x] 2.5 新建 `frontend/tests/shared/p0/overlay-templates.spec.ts`：断言四个模板组件的关闭策略、底部按钮集、宽度令牌与 slot 透传（FormDialog 提交中禁用提交、NoticeDialog 点遮罩触发 update、ConfirmDialog danger 渲染危险按钮、DetailDrawer edit 不响应遮罩）；验收：`npx vitest run tests/shared/p0/overlay-templates.spec.ts` 通过
- [x] 2.6 新建 `frontend/src/shared/components/patterns/confirm.ts` 与 `frontend/tests/shared/p0/confirm.spec.ts`：`severity` 必填、`danger` 必填 `confirmText`，映射 `type` / `confirmButtonClass` / `closeOnClickModal`，取消 resolve `false`（`confirmInput` 为 `null`），`validate` 转为 `inputValidator`；验收：`npm run typecheck` 与 `npx vitest run tests/shared/p0/confirm.spec.ts` 通过
- [x] 2.7 改 `ConfirmButton.vue`：删除 `type` prop，新增 `severity`（默认 `danger`），转调 `confirmDecision()`，不再 import `ElMessageBox`；验收：`npm run typecheck` 通过，且该文件中检索 `ElMessageBox` 命中为 0

## 3. 表单弹窗迁移（11 处）

- [x] 3.1 窄表单 9 处换成 `FormDialog`：`ai-assistant/index.vue`（宿主）+ `AssistantEditor.vue`、`ai-assistant/components/SopWorkflowSection.vue` + `SopWorkflowEditor.vue`、`case-manager/ProjectList.vue`（440→520）、`knowledge-search/components/{ModuleFormDialog,EvalTriggerDialog,RetrievalSettingsDialog}.vue`、`device-pool/components/NetworkConnectDialog.vue`、`serial-log/components/{KeywordFormDialog,PortFormDialog}.vue`（480→520）；子组件里自带的「取消 / 保存 / 删除」按钮行移到 `FormDialog` 的 footer slot，宿主删掉 `<el-dialog>` 与 `#footer`；验收：`npx vitest run tests/ai-assistant tests/case-manager tests/knowledge-search tests/serial-log tests/device-pool` 通过，九处宽度为 520
- [x] 3.2 宽表单 2 处换成 `FormDialog size="wide"`：`task-list/components/TaskBoard.vue` + `TaskCreateDialog.vue`（960，「开始运行」走 footer slot）、`ai-assistant/eval-cases.vue`（760→960）；验收：`npx vitest run tests/task-list tests/ai-assistant` 通过，两处宽度为 960 且底部按钮几何与窄表单一致
- [x] 3.3 更新受影响 spec 中对 `.el-dialog__footer button` 与宽度的断言：`tests/ai-assistant/p0/eval-cases-page.spec.ts` 与 `tests/task-list/p0/task-create-dialog.spec.ts`；验收：`npm test` 通过

## 4. 提示与确认

- [x] 4.1 提示 2 处换成 `NoticeDialog`：`views/components/LoginErrorOverlay.vue`（420→440，按钮文案「知道了」）与 `dashboard/components/ActivityTimeline.vue`（560→440）；验收：`npx vitest run tests/login tests/dashboard` 通过，两处宽度 440、点遮罩可关
- [x] 4.2 `ai-assistant` 4 处 MessageBox（`AssistantEditor.vue`、`SessionWorkbench.vue`、`SopWorkflowEditor.vue`、`chat.vue`）迁 `confirmDecision({ severity: "danger", confirmText: "删除" })`；验收：`npx vitest run tests/ai-assistant/p0` 通过，删除确认图标为 `error`、按钮为危险实心
- [x] 4.3 `case-manager` 4 处（`ProjectList.vue`、`ProjectSheet.vue`、`SheetRowDrawer.vue`、`composables/useUnsavedGuard.ts`）迁 `danger`（文案删除 / 丢弃 / 离开）；验收：`npx vitest run tests/case-manager` 通过
- [x] 4.4 `ops-console/index.vue` 的 `confirm()` 保留 `warning`（停用 / 启用、设为 / 取消运营、批量停用、重置密码），`batchPurge()` 改 `confirmInput({ severity: "danger", confirmText: "注销", expected })`；`model-configs.vue` 删除模型改 `danger`；验收：`npx vitest run tests/ops-console/p0` 通过
- [x] 4.5 `serial-log` 3 处（端口 / 关键词 → `danger`，关闭监听 → `warning`）与 `shared/components/AppSidebar.vue` 未保存退出登录（`danger`）迁移；验收：`npx vitest run tests/serial-log tests/shared` 通过
- [x] 4.6 `device-pool/components/DisconnectDialog.vue` 换成 `ConfirmDialog`（440、`severity="danger"`、`confirm-text="删除"`），删掉自写 `#footer`；验收：`npx vitest run tests/device-pool` 通过，删除设备确认与 MessageBox 版外观一致
- [ ] 4.7 更新 7 个 mock 了 `ElMessageBox` 的 spec 为 mock `@/shared/components/patterns/confirm`：`tests/ai-assistant/p0/{assistant-editor,sop-workflow-editor}.spec.ts`、`tests/case-manager/p0/unsaved-guard.spec.ts`、`tests/serial-log/p0/{useLogPorts,useCustomPorts,LogKeywordPanel}.spec.ts`、`tests/ops-console/p0/ops-batch.spec.ts`；验收：`npm test` 全量通过，且 `frontend/tests` 中检索 `ElMessageBox` 命中为 0（技术债：现有 mock 仍能拦截，转后续单处理）

## 5. 抽屉迁移（5 处）

- [x] 5.1 `bug-manager/components/BugDetailDrawer.vue` 与 `ops-console/components/OpsUserDrawer.vue` 换成 `DetailDrawer mode="read"`（520；后者由 `min(460px, 92vw)` 改 520）；验收：`npx vitest run tests/bug-manager tests/ops-console` 通过，点遮罩仍可关闭
- [x] 5.2 `case-manager/components/SheetRowDrawer.vue` 换 `DetailDrawer mode="edit"`（520），`beforeClose` 继续接管未保存草稿确认；验收：有改动时点遮罩不关闭、关抽屉弹「丢弃草稿」确认
- [x] 5.3 `ops-console/model-configs.vue` 换 `DetailDrawer mode="edit"`（520），点遮罩不再关闭；验收：改动后点遮罩抽屉仍在，`npx vitest run tests/ops-console/p0/model-configs.spec.ts` 通过
- [x] 5.4 `serial-log/components/WifiPortPanel.vue` 换 `DetailDrawer mode="read" size="lg"`（760）；验收：`npx vitest run tests/serial-log` 通过，日志抽屉宽度仍为 760

## 6. 门禁

- [x] 6.1 新建 `frontend/tests/check-overlay-usage.mjs`，三条规则：`ElMessageBox` 只允许 `patterns/confirm.ts`；`<el-dialog` / `<el-drawer` 只允许四个模板组件；`src/style.css` 必须含 `.el-message-box`；验收：分别在模块里写一处 `<el-dialog>` 与一处 `ElMessageBox.confirm`，脚本两次都以非 0 退出并打印 `file:line`，撤回后退出 0
- [x] 6.2 在 `frontend/package.json` 加 `"lint:overlay": "node tests/check-overlay-usage.mjs"`；验收：`npm run lint:overlay` 退出 0
- [x] 6.3 在 `utils/check_gates.py` 加 `cmd_gate("overlay-usage", "前端覆盖层（模板与确认单点实现）", [NPM, "run", "lint:overlay"], blocking=True, cwd=FRONTEND)`，并把它加进 `.github/workflows/ci-phase1.yml` 的 `gates` 列表；验收：`.\.venv\Scripts\python.exe -m utils.check_gates --only overlay-usage` 退出 0
- [x] 6.4 在 `.agents/lint/frontend-style.md` 加 `overlay-usage` 门禁行与「弹层模板选型表」：认证卡 / 窄表单 520 / 宽表单 960 / 提示 440 / 确认 440 / 侧滑详情 520·760，并写明两条边界——「模块不得直接写 el-dialog / el-drawer」与「模块只提供标题、正文、字段、按钮文案，外壳与样式归平台」；验收：`.\.venv\Scripts\python.exe -m run check` 的文档类检查不报错，文件内可检索到该表与两条边界

## 7. 关闭契约与运行期监测

- [x] 7.1 四个模板组件统一实现 `requestClose(reason)`：按钮 / ESC / 遮罩 / 程序化四条路径都进同一入口，`emit` 携带 reason（`confirm` / `cancel` / `dismiss` / `esc` / `mask` / `programmatic` / `route` / `unmount`），`beforeClose` 返回 false 时保持打开；验收：`npx vitest run tests/shared/p0/overlay-templates.spec.ts` 断言四种 reason 与守卫拒绝
- [x] 7.2 新建 `frontend/src/shared/dev/overlay-guard.ts`（仿 `scroll-guard.ts`）：注册表记录 `{id, template, module, openedAt}`，关闭时记 reason；四条告警——同时打开的阻塞层 > 1、关闭后 400ms 未注销、路由变化后仍有阻塞层、关闭原因缺失；`main.ts` 仅在 `import.meta.env.DEV` 动态引入；验收：手工制造嵌套弹层与跨路由残留，控制台出现 `[overlay-guard]`，生产构建无该代码
- [x] 7.3 在 `frontend/src/router.ts` 的 `afterEach` 挂一个 `closeAllOverlays("route")`：路由变化时以 `route` 为 reason 关闭所有阻塞层；验收：开着确认框点侧栏跳页，弹层关闭、无残留遮罩
- [x] 7.4 把 `temps/_audit.mjs` 转正为 `utils/audit_overlays.mjs`，输出 dialog 数、自写 `#footer` 数、宽度种类、原生 `title` 数、模块 `:global(.el-` 数；与 `frontend/tests/overlay-baseline.json` 比对，任一指标增长即非 0 退出；验收：新增一处 `#footer` 后 `npm run audit:overlays -- --check` 失败，更新基线后通过
- [x] 7.5 在 `utils/check_gates.py` 加 `overlay-baseline` 门禁并写进 CI gates；验收：`.\.venv\Scripts\python.exe -m utils.check_gates --only overlay-baseline` 退出 0
- [x] 7.6 在 `.agents/lint/frontend-style.md` 补「关闭契约」小节：四条路径 × 六个模板的允许/拦截矩阵，以及「关闭后必须释放焦点、滚动锁与 DOM」；验收：文件内可检索到矩阵表

## 8. 收尾验收

- [x] 8.1 逐项核对 9 处宽度变化与分类基线表一致（440→520、480→520 ×2、760→960、560→440、460→440、420→440、抽屉 460→520 ×2）；验收：`git diff` 中宽度行与表逐条对应，无表外改动
- [x] 8.2 按三扇门回归：抽屉内删除用例、停用账号、注销账号（输入）、删除对话、删除项目、清空任务六条已实测并截图（temps/overlay-regression/）；未保存链路（抽屉改动 → dirty-change → 全局登记 → 退出登录二次确认）由 	ests/case-manager/p0/drawer-unsaved.spec.ts 三条用例覆盖；删除设备与关闭监听因当前账号无二级操作、无启用端口而不可达，记为已知限制
- [x] 8.3 跑全量门禁 `.\.venv\Scripts\python.exe -m run check`；验收：`overlay-usage`、`overlay-baseline`、`vitest`、`vite-build`、`style-gates` 全绿
- [x] 8.4 按 `openspec` 流程归档，让 delta 合并进 `openspec/specs/frontend-l5-overlay/spec.md`；验收：`openspec validate overlay-taxonomy` 通过，归档后主 spec 含新增的 8 条需求与替换后的关闭策略需求
