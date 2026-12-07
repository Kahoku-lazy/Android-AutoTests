## Why

平台四类基础元素已经出现明显的多头实现：

- 表格：11 个列表页、14 个 `AppTable`，存在 3 种纸面（默认硬影 / ops 无影 / device 渐变表头）与 2 套字号（默认 16/20、ops 20/16）。
- 按键：`DoodleBtn` 79 处、`control-key` 53 处、`el-button` 8 处，另有 20+ 页面私有键类；同一动作在 ai-assistant、case、serial、knowledge 有 3 种以上外观。
- 标签：9 个类族（`ops-kind` / `ops-identity` / `bug-status` / `bug-badge` / `eval-chip` / `vis-chip` / `session-status` / `chat-composer__chip` / `sop-card__chip`），边框 1/1.5/2px、圆角 0/2/4px、字号 16/20 混用，没有共享组件。
- 搜索：5 页已用 `control-search`，serial 仍是 `sketch-kit` 虚线，`CasePicker` 自绘原生 input。

上一轮（`rework-ops-controls-shared`）只解决了「样式契约 + 类池 + 门禁」，无状态控件的重复样式被收掉了，但**带状态控件的结构重复没有收**：分页 markup 在 8 个文件各写一遍，标签语义色在 6 个模块各写一遍。本变更把后者抽成组件池。

## What Changes

- 新增 5 个共享组件（`shared/components/controls/`）：`ControlPager`、`ControlChip`、`ControlSearch`、`ControlSelect`、`ControlSeg`。
- 组件只负责行为、结构、无障碍契约；皮肤仍由 `control-*` 类与 `--comp-control-*` 令牌决定，组件内部不写几何字面量。
- 新增 dev-only 组件看板 `/dev/controls`，一次渲染全部变体；生产构建不注册该路由。
- 扩展 `controls.manifest.json`：新增 `components` 段（文件、允许 props、依赖的类、状态），门禁批 7 增加「组件被使用时不得再写同类私有样式」。
- 分批迁移：分页 8 页 → 标签 6 文件（ai-assistant 暂缓）→ 搜索/下拉 7 处 → 分段 3 处。
- 退役边界：列表页不再新增 `DoodleBtn`；`DoodleBtn` 只保留在表单 / 弹窗 / 空态；私有键类只降不增。

## Impact

- 新增：`shared/components/controls/*.vue`（5 个）、`views/dev-controls.vue`、`tests/shared/controls/*.spec.ts`、门禁与 manifest 扩展、OpenSpec spec delta。
- 修改：8 个分页页、6 个标签文件、7 处搜索/下拉、3 处分段；删除对应私有 CSS 与 markdown。
- 不改：`AppTable` / `FilterTabs` / `DoodleBtn` / 表格纸面 / 布局；`sketch-kit` 表单域保持虚线。
- 验证：门禁七批、`typecheck`、`vitest`、8 页 × 1440/1280 截图、看板截图。

## Non-goals

- 不做整页模板（`ListPage`），不抽布局。
- 不替换 `DoodleBtn`（只冻结新增，退役另立变更）。
- 不在本变更内迁移 `ai-assistant`（其 `SessionWorkbench.vue` 正在并发重构）。
- 不把 `select` / `date` / `switch` 之外的 Element Plus 控件纳入。

## Decisions

| 决策 | 取值 | 理由 |
| --- | --- | --- |
| 组件 vs 类的边界 | 有状态 / 有 a11y 契约 / 结构会重复 → 组件；纯视觉 → 类 | 避免 `ControlButton` 这类纯透传包装 |
| `ControlChip` 的类型色 | tone 五档 + 外层注入 `--comp-chip-accent` | 组件不认业务值，ops 四种类型色由模块类注入 |
| `ControlPager` 是否内置 page-size | 不内置，`#lead` 插槽承载 | 避免与「显示行数」耦合 |
| ai-assistant 迁移时机 | 本变更排除，等并发重构落地后另立 | 避免冲突 |
