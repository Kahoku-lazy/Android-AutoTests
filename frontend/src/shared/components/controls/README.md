# 控件池边界

## 按键

- 全站只有两种 tone：普通（浅色小键）与危险（红底键）。破坏性操作用危险，其余用普通。
- 列表页、工具条、表格操作列使用原生 `<button class="control-key ...">`；表单、弹窗、空态、确认操作使用 `DoodleBtn`，它只输出这两个 tone。
- 图标键用 `control-key--icon`，尺寸用 `control-key--sm` / `control-key--lg`；它们不引入新的语义色。
- 不再使用 `el-button` 承载业务操作，也不新增 `xx-btn` 私有类。

## 标签

- 标签只有两种形态：`ControlChip variant="type"`（方角）与 `variant="status"`（胶囊）。
- 类型只有三档色：`info`（蓝）/ `warning`（琥珀）/ `neutral`（墨）。
- 状态只有四档色：`running`（蓝）/ `success`（绿）/ `warning`（琥珀）/ `danger`（红）；中性状态复用 `neutral`。
- `dot` 只对 `status` 生效；`type` 不允许圆点。
- 模块不得定义 `-(chip|badge|tag|pill)` 私有类；新语义只能复用已有 variant/tone。

## 非标签原子

- 附件：`atoms/AttachmentChip`（带删除交互）。
- 区块装饰：`atoms/SectionTag`。
- 状态点：`atoms/StatusDot`（10px 圆点 + aria-label）。
- 图标徽标（`bug-id__badge`、`lp-badge`、`lk-badge`、`dev-id__badge`）与导航角标（`sidebar-menu__badge`）保留私有类，它们不是内容标签。

## 卡片

- 卡片表面只用 `.surface`，差异用 `--dashed` / `--sketch` / `--flat` 三个修饰。
- 布局只用 `.card--center` / `--peer` / `--info` / `--step`；模块不再写描边、圆角、阴影、卡片内边距。
- 多卡网格只用 `.card-grid` + `--five` / `--auto`。

## 表格

- 页面统一使用 `AppTable`，只有 flat 一种皮肤；不再传 `skin`，模块样式只允许设置强调色与列宽。
- `shared/styles/table.css` 提供 `.filter-bar` / `.toolbar-label` / `.table-toolbar` 等外围布局，不在模块里重复定义。

## 分页、分段与页签

- 分页只用 `ControlPager`，`#lead` 插槽承载「显示行数」。
- 互斥小分段用 `ControlSeg`；筛选页签用 `FilterTabs`，两者不互换。
- 页签只有 `FilterTabs` 一个组件：`default`（胶囊筛选）/ `solid`（控件条）/ `boxed`（方角手绘）；`boxed` 的激活色用 `accent` 传令牌。

## 私有例外登记

| 类 | 位置 | 原因 |
| --- | --- | --- |
| `bug-id__badge` / `lp-badge` | bug / serial | 图标徽标，不是文本标签 |
| `lk-badge` / `dev-id__badge` | serial / device | 图标徽标 / 头像徽标 |
| `sidebar-menu__badge` | AppSidebar | 导航角标，跟随侧栏字号令牌 |

新增例外必须先登记到本表，并在 `frontend/tests/controls.manifest.json` 的 `adopters` 或 `deprecated` 中留痕。
