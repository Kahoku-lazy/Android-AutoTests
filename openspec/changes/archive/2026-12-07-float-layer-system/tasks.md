## 1. 令牌与 popper 皮肤

- [x] 1.1 在 `frontend/src/shared/styles/tokens.css` 的 `:root` 段新增 `--comp-popper-bg`（`var(--app-bg-card)`）/ `-border`（`1px solid var(--color-ink-79)`）/ `-radius`（`var(--app-radius-sm)`）/ `-shadow`（`4px 4px 0 0 var(--color-indigo-13)`）/ `-pad`（`var(--app-space-xs) var(--app-space-sm)`）五个令牌；验收：`cd frontend && npm run lint:styles` 通过，且 `git diff` 中没有新增色值字面量
- [x] 1.2 在 `frontend/src/style.css` 新增 `.el-popper` 基类皮肤：背景 / 描边 / 圆角 / 阴影取 `--comp-popper-*`，`is-light` 与 `is-dark` 同值，内边距取 `--comp-popper-pad`，箭头隐藏并保留 6px 偏移；验收：打开 tooltip、popover、dropdown 与一个 select 下拉，四者底色 / 描边 / 圆角 / 阴影方向一致
- [x] 1.3 确认 toast 未受影响：`ElMessage` 仍走 `.el-message` 的纸面规则；验收：任一保存成功提示外观与改动前一致，`npm run lint:styles` 通过

## 2. 菜单项状态色

- [x] 2.1 在 `style.css` 补 `.el-dropdown-menu__item` 与 `.el-select-dropdown__item` 的悬停 / 选中 / 禁用三态：悬停底 `--app-highlight`、悬停文字 `--app-text-primary`、选中字重 `--app-font-weight-heavy`、禁用文字 `--app-text-disabled`；验收：悬停「强制释放」为柠黄底墨字，选中项更重，禁用项为灰字且悬停不变

## 3. AppTooltip

- [x] 3.1 新建 `frontend/src/shared/components/AppTooltip.vue`：props 为 `content` / `placement`（默认 `top`）/ `disabled` / `offset`（默认 6），默认 slot 承载唯一引用元素，内部只用 `el-tooltip`，不写任何颜色；验收：`cd frontend && npm run typecheck` 通过
- [x] 3.2 新建 `frontend/tests/shared/p0/AppTooltip.spec.ts`：断言 content 透传、`disabled` 时不渲染气泡、`placement` 生效、slot 元素仍是可聚焦 / 可悬停的原元素；验收：`npx vitest run tests/shared/p0/AppTooltip.spec.ts` 通过

## 4. 迁移 53 处原生 title

- [x] 4.1 `shared` 8 处：`AppSidebar.vue` 7 处（折叠态导航名、展开/收起按钮）改为 `aria-label` + `AppTooltip`，`SketchCard.vue` 1 处（删除按钮）同上；验收：`npx vitest run tests/shared` 通过，折叠侧栏悬停可看到名称
- [x] 4.2 `ai-assistant` 14 处：`AssistantCard` 5、`SessionWorkbench` 5、`ChatComposer` 3、`evals.vue` 1（评分点）；`evals.vue` 的 `iframe title` 保留；验收：`npx vitest run tests/ai-assistant` 通过，卡片标题截断处悬停有纸面提示
- [x] 4.3 `ops-console` 7 处：`model-configs` 4、`index` 2、`OpsModelAddressCell` 1；验收：`npx vitest run tests/ops-console` 通过
- [x] 4.4 `device-pool` 7 处：`index` 4、`DeviceIdentityCell` 2、`DeviceActionsCell` 1（「更多操作」保留 `aria-label`，`title` 改 `AppTooltip`）；验收：`npx vitest run tests/device-pool` 通过，图标按钮仍有可访问名
- [x] 4.5 其余 17 处：`case-manager` 4（`SheetTable` 3、`CaseChip` 1）、`task-list` 5（`TaskBoard` 4、`CasePicker` 1）、`bug-manager` 3（`index` 2、`BugIdentityCell` 1）、`knowledge-search` 2（`HitCard`、`ModulePanel`）、`report-generator` 3（`index` 2、`viewer` 1）；验收：`npx vitest run tests/case-manager tests/task-list tests/bug-manager tests/knowledge-search tests/report-generator` 通过

## 5. popover 皮肤收回全局

- [x] 5.1 删除 `case-manager/components/SheetColumnMenu.vue` 的 `:global(.el-popover.case-col-pop)` 规则；`popper-class` 仅在需要宽度 / 最大高度时保留，`SheetColumnMenu` 因宽度已由 `:width="196"` 给出，一并删除该 class；验收：列设置气泡与其它 popper 外观一致，`npx vitest run tests/case-manager` 通过

## 6. 门禁

- [x] 6.1 新建 `frontend/tests/check-float-usage.mjs`，三条规则：非白名单标签上的 `title` / `:title` 命中为 0（白名单 `iframe`、`el-*` 组件、原生表单控件）；`:global(.el-popper` 命中为 0；`<el-tooltip` 只允许出现在 `AppTooltip.vue`；验收：分别给一个 `<span>` 加 `title`、写一处 `:global(.el-popper`、写一处裸 `<el-tooltip>`，三次都以非 0 退出并打印 `file:line`，撤回后退出 0
- [x] 6.2 在 `frontend/package.json` 加 `"lint:float": "node tests/check-float-usage.mjs"`；验收：`npm run lint:float` 退出 0
- [x] 6.3 在 `utils/check_gates.py` 加 `cmd_gate("float-usage", "前端浮层（tooltip / popper 单点实现）", [NPM, "run", "lint:float"], blocking=True, cwd=FRONTEND)`，并加进 `.github/workflows/ci-phase1.yml` 的 `gates` 列表；验收：`.\.venv\Scripts\python.exe -m utils.check_gates --only float-usage` 退出 0
- [x] 6.4 在 `.agents/lint/frontend-style.md` 加 `float-usage` 门禁行与「浮层层级表」：阻塞层（modal / drawer）与非阻塞层（tooltip / popover / dropdown / select 下拉 / toast）各管什么；验收：该文件内可检索到该表，`.\.venv\Scripts\python.exe -m run check` 文档类检查不报错

## 7. 收尾验收

- [x] 7.1 逐页回归：Playwright 打开 11 个页面/弹层，实际展开 16 处 select 与 1 处 date-picker 并截图（temps/select-regression/）；EvalTriggerDialog 2 处（评测面板未在默认视图渲染）、evals.vue 第二处（选中对象后才出现）、ModelEditorDrawer 第四处（语音类型才出现）、dev-controls 第二处（inner ControlSelect 未单独渲染）四处为条件字段，记为已知限制
- [x] 7.2 跑全量门禁 `.\.venv\Scripts\python.exe -m run check`；验收：`float-usage`、`vitest`、`vite-build`、`style-gates` 全绿（全量 run check 33/34：唯一失败是 session-workbench.spec 在并发负载下的超时抖动，单独重跑 18/18 通过）
- [x] 7.3 按 `openspec` 流程归档，把 delta 合并进 `openspec/specs/frontend-l5-float-layer/spec.md`；验收：`openspec validate float-layer-system` 通过，归档后主 spec 含 5 条需求与 Purpose
