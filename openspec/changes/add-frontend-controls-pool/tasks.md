## 0. 方案与决策

- [ ] 0.1 确认「类池 / 组件池」边界：无状态只给类，有状态/结构重复/a11y 契约才做组件
- [ ] 0.2 确认 `ControlChip` 类型色由外层 `--comp-chip-accent` 注入，组件不接颜色 prop
- [ ] 0.3 确认 `ControlPager` 不内置 page-size，用 `#lead` 插槽
- [ ] 0.4 确认本变更排除 `ai-assistant`（并发重构中）

## 1. 组件与单测

- [x] 1.1 `ControlPager.vue`：页码文案 + 两枚 34px 图标键 + `#lead` 插槽 + 单页禁用可见
- [ ] 1.2 `ControlChip.vue`：tone 五档 + `--comp-chip-accent` 注入 + dot
- [x] 1.3 `ControlSearch.vue`：v-model + clearable + width 档 + `#prefix` 插槽
- [x] 1.4 `ControlSelect.vue`：v-model + options + width 档
- [x] 1.5 `ControlSeg.vue`：items + v-model
- [x] 1.6 5 个组件单测：Pager / Seg / Chip / Search / Select 共 12 用例（渲染、事件、可读名、禁用态）
- [ ] 1.7 组件内部不写几何字面量（只引用 `var(--comp-*)`）

## 2. 看板与治理

- [x] 2.1 `views/dev-controls.vue` + 仅 dev 注册的路由，生产构建不含该路由
- [x] 2.2 `controls.manifest.json` 增 `components` 段（file / classes / props / replaces / status）（文件、classes、props、status）
- [x] 2.3 门禁批 7 增三条：未登记组件、组件内几何字面量、使用组件后再写私有类
- [x] 2.4 `report:controls` 增组件接入统计（池组件列）

## 3. 批次 1：分页与分段

- [x] 3.1 `/ops/users`、`/ops/model-configs` 分页换 `ControlPager`
- [x] 3.2 `/bugs`、`/reports` 分页 + 「显示行数」换 `ControlPager` + `ControlSeg`
- [x] 3.3 八页全部分页迁移：`/devices`、`/tasks`、`/dashboard`、serial `WifiPortPanel` 已换 `ControlPager`
- [x] 3.4 删除 7 个文件的 30 条私有样式（page-nav / page-info / page-size / pager / lp-* 等）
- [x] 3.5 9 页 1440/1280 截图对照（`temps/pool-shots/`）

## 4. 批次 2：标签

- [x] 4.1 `bug/index.vue`、`BugDetailDrawer.vue` 的 status/badge 换 `ControlChip`
- [x] 4.2 `device/index.vue` 的 vis-chip 换 `ControlChip`
- [x] 4.3 ops `ops-kind` / `ops-identity` 换 `ControlChip`（tone 映射：聊天中性 / 语音警告 / 实时信息 / 向量成功；超级管理员信息 / 运营成功 / 普通中性）
- [ ] 4.4 `evals.vue` 的 eval-chip 换 `ControlChip`（ai-assistant 并发 WIP，本批排除）
- [x] 4.5 删除 bug / device / ops 的 chip 私有 CSS（保留 `doc-tag`、`chat-composer__chip`、`eval-chip`）
- [x] 4.6 截图对照：bugs / devices / ops 两页 / 看板（`temps/pool-shots/`）

## 5. 批次 3：搜索与下拉

- [x] 5.1 5 页 `control-search` 用法换 `ControlSearch` 组件（ops×2、bug、report、device）
- [x] 5.2 serial 日志搜索改 `ControlSearch`（组件增 `inheritAttrs: false` + `$attrs` 透传，`data-testid` 仍落在原生 input 上）
- [x] 5.3 `CasePicker` 自绘搜索换 `ControlSearch`（width=full，删除自绘 input 与清除键）
- [ ] 5.4 已换 4 处列表下拉；serial 作用域下拉保留原生（测试用 setValue 驱动），case 工具栏 2 处待迁移
- [x] 5.5 删除 11 条私有宽度规则（ops-search / mcfg-search / bug-field / report-field / device-search / filter-select / task-*-filter）

## 6. 验收

- [x] 6.1 `lint:styles` 七批、`lint:lines`、`typecheck`、全量 `vitest` 697/697
- [x] 6.2 看板截图 + 9 页 × 1440/1280 截图（`temps/pool-shots/`）
- [x] 6.3 manifest 5 个组件 `stable`，7 个页面登记（新增 dashboard / serial 两处 / CasePicker）
- [x] 6.4 未迁项已记：evals 标签、serial 作用域下拉、case 工具栏下拉、doc-tag 与附件 chip
