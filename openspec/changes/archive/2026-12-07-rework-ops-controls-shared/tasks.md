## 1. 共享契约

- [x] 1.1 新增 `shared/styles/controls.css`：`.control-search`、`.control-key`、`.control-key--icon`、`.control-key--lg`、`.control-key--danger`、`.control-key--primary`、`.control-key--save`、`.control-key__icon`
- [x] 1.2 `shared/styles/tokens.css` 新增 `--comp-control-*` 令牌组（描边、圆角、高度、图标、禁用、主操作三色、危险笔画、保存渐变）
- [x] 1.3 `main.ts` 全局引入 `controls.css`（`sketched-kit.css` 之后）

## 2. 页面迁移（模型配置）

- [x] 2.1 搜索框改 `.control-search`（宽度留在页面类）
- [x] 2.2 工具条「新建模型」改原生 `control-key control-key--primary`
- [x] 2.3 行内编辑 / 删除改 `control-key control-key--icon [--danger]`，保留 `aria-label` + `title`
- [x] 2.4 翻页键改 `control-key control-key--icon control-key--lg`，保留箭头与可读名
- [x] 2.5 抽屉底部「取消 / 保存」改 `control-key` / `control-key--save`
- [x] 2.6 删除 `model-configs.style.css` 里对应的重复几何（`.ops-primary`、行内键宽度、抽屉底部键）

## 3. 验证

- [x] 3.1 `npm run lint:styles` / `npm run lint:lines` / `npm run typecheck` 通过（期间被 report-generator/viewer 的并发改动短暂阻塞，对方修正后已恢复）
- [x] 3.2 `npx vitest run tests/ops-console` 通过
- [x] 3.3 实页对照：模型页与改前计算样式一致（搜索 2px 灰边、键 30px、主键蓝/青/灰白、翻页 34px、抽屉底部 3px 灰边）
- [x] 3.4 键盘可达：Tab 能聚焦行内键与翻页键，可读出「编辑 / 删除 / 上一页 / 下一页」
- [x] 3.5 `/ops/users` 视觉不受影响（本变更未迁移该页，共享规则保持原样）

## 4. 页面迁移（用户管理）

- [x] 4.1 搜索框 `.control-search`（宽度保留 `.ops-search`）
- [x] 4.2 批量停用 / 批量注销改 `control-key` / `control-key--danger`，保留 `data-testid` 与选中计数
- [x] 4.3 翻页键改 `control-key--lg` + 内联 chevron
- [x] 4.4 行内「管理」改 `control-key`
- [x] 4.5 删除 `index.style.css` / `table.style.css` 的 `.ops-bulk :deep(.doodle-btn)`、`.ops-search :deep(...)`、`.ops-page-nav :deep(...)`、`.ops-row-actions :deep(...)` 共 8 段
- [x] 4.6 清掉失去引用的令牌 `--ops-avatar-gap` / `--ops-stroke-mid` / `--size-icon` / `--tint-blue`

## 5. 分段控件与翻页

- [x] 5.1 `FilterTabs` 增加 `variant` 属性（默认胶囊不变），新增 `filter-tabs--solid` 皮肤，几何取 `--comp-control-*` / `--comp-control-tabs-*`
- [x] 5.2 ops 两页改用 `variant="solid"`，删除 `index.style.css` 的 `.filter-tab` 三段覆盖
- [x] 5.3 清理失去引用的 `--ops-filter-pad-x` / `--tint-blue-strong`
- [x] 5.4 实测：分段项 2px / 3px / 34px，选中墨边 + 蓝淡底，未选浅灰边 + 白底；翻页键 34×34
- [x] 2.7 `model-configs.vue` 拆分出 `components/ModelEditorDrawer.vue`（编辑逻辑与抽屉模板独立），页面 295 行 / 抽屉 433 行，满足 vue-file-size < 500
- [x] 3.6 抽屉底部说明文字补常规字重 + 次级色（拆分后不再被 `.ops-drawer` 选择器覆盖）

## 6. 治理与阶段 2 首页

- [x] 6.1 新增 `frontend/tests/controls.manifest.json`（类 / 变体 / adopters / owner）
- [x] 6.2 `check-style-gates.mjs` 新增批 7：类名清单、登记、图标键可读名、清单与 CSS 双向一致
- [x] 6.3 新增 `npm run report:controls` → `tests/reports/controls-report.md`（模块接入矩阵）
- [x] 6.4 新增 `.control-select`（与 `.control-search` 同几何，供 `el-select` 套用）
- [x] 6.5 修复 `.control-search` 被全局 `.el-input__wrapper` 的 `!important` 压过的问题（搜索框实际一直沿用全局墨边）
- [x] 6.6 阶段 2 首页 `/bugs` 接入：FilterTabs solid、搜索/下拉实线、翻页图标键、同步键与行内「查看」改 `control-key`，并登记 manifest

## 7. 阶段 2 · 设备页（硬边皮肤退休）

- [x] 7.1 工具条「局域网 / 刷新」改 `control-key` / `control-key--primary`（原生 button，刷新中改用文案 + 禁用，不再有 EP loading 旋转）
- [x] 7.2 筛选 / 搜索改 `control-select` / `control-search`，删除 `DevicePoolView.style.css` 里 `.el-input__wrapper` / `.el-select__wrapper` 的硬边覆盖
- [x] 7.3 翻页改 `control-key--lg` 图标键；`.page-info` 字号 20 → 16
- [x] 7.4 删除 `.action-bar-btn` 三个私有键样式块
- [x] 7.5 spec delta：`frontend-doodle-button` 两条 requirement —— 承载清单收窄为「侧栏退出键 + 抽屉一键清空键」，设备控制条改走 `control-*`
- [x] 7.6 登记 manifest；实测 1440/1280：搜索/筛选 `2px + 3px`、翻页 34px、工具条键中性 / 主操作两档

## 8. 阶段 2 · 测试报告页

- [x] 8.1 `FilterTabs variant="solid"`（带计数徽标）
- [x] 8.2 搜索与日期区间改 `control-search`；区间外层复用同一外框，实测 1440/1280 均为 2px ink/0.22 + 3px
- [x] 8.3 翻页改 `control-key--lg` 图标键；「查看报告」→ `control-key`
- [x] 8.4 登记 manifest（owner: report）；spec 增补「日期区间复用同一外框」场景

## 9. 阶段 2 · 任务清单页

- [x] 9.1 「新建任务」→ `control-key--primary`（原 teal 硬边键退休）
- [x] 9.2 工作流 / 执行状态两个下拉改 `control-select`
- [x] 9.3 翻页改 `control-key--lg` 图标键；删除 `.page-nav-btn` 私有样式
- [x] 9.4 行内「关闭 / 重新执行 / 报告」→ `control-key--danger` / `--primary` / 中性；移除 `DoodleBtn` 依赖
- [x] 9.5 登记 manifest（owner: task）；实测 1440/1280 下拉 2px+3px、翻页 34px
- [x] 9.6 遗留：`CasePicker` 的 `⌕` 自定义搜索仍是私有实现（弹层内，未纳入本阶段）；「调试·清空」保留共享 `ConfirmButton`（危险实心，属调试例外）

## 10. CI 验证与共享层补齐

- [x] 10.1 在干净检出（dedicated worktree）上跑通 CI 两个 job 的全部门禁：python 20/20、frontend 10/10
- [x] 10.2 补齐共享层依赖闭包（`patterns/{ConfirmDialog,DetailDrawer,FormDialog,NoticeDialog,confirm}`、`helpers/report-view.ts`、`TaskRecord.view_kind`），修复干净检出构建与 `vue-tsc` 失败
- [x] 10.3 本地工作区里并发改动引入的 11 项门禁红已定位并修正（prettier / 虚线 / ruff format / openapi 基线 / linting 边 / silent-except），随对应用户的变更一起提交
