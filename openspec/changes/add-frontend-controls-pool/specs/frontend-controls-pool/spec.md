## ADDED Requirements

### Requirement: 控件池分两层，视觉走类、行为走组件

平台控件 SHALL 以两层提供：纯视觉、无状态的控件只提供 `control-*` 类，由页面直接写在原生元素上；有内部状态、结构重复 ≥3 处、或需要统一无障碍契约的控件 MUST 提供共享组件。系统 MUST NOT 为纯视觉元素提供只透传 props 的包装组件（例如 `ControlButton`）。

#### Scenario: 无状态控件不包装成组件

- **WHEN** 页面需要一个工具条主键
- **THEN** 使用原生 `<button class="control-key control-key--primary">`，不存在对应的 Vue 包装组件

#### Scenario: 有状态控件以组件提供

- **WHEN** 页面需要分页、搜索、下拉、分段或语义标签
- **THEN** 使用 `shared/components/controls/` 下的对应组件，页面不再重写该结构

### Requirement: ControlPager 契约

分页组件 MUST 渲染「第 X / Y 页」文案（传入 `count` 时追加「共 N 条」）与两枚 34×34 图标键；两键 MUST 具备 `aria-label` 与 `title`（「上一页」「下一页」），只有一页时 MUST 保持可见且禁用。组件 MUST NOT 内置「显示行数」，需要时由 `#lead` 插槽承载。

#### Scenario: 分页键常驻且可读

- **WHEN** 只有一页数据
- **THEN** 两枚翻页键仍渲染、均不可点击，且可访问名分别为「上一页」「下一页」

#### Scenario: 显示行数由插槽承载

- **WHEN** 页面需要每页条数切换
- **THEN** 通过 `#lead` 插槽传入 `ControlSeg`，`ControlPager` 本身不接收 page-size 属性

### Requirement: ControlChip 契约

标签组件 MUST 统一为 2px 描边、2px 直角、16px 文字；SHALL 支持 `neutral / success / warning / danger / info` 五档语义色与可选圆点。业务类型色 MUST 由外层类注入 CSS 变量 `--comp-chip-accent`，组件 MUST NOT 接收颜色字符串或业务枚举属性。

#### Scenario: 同一状态在多页外观一致

- **WHEN** 比较 `/bugs`、`/devices`、`/ops/users` 的状态标签计算样式
- **THEN** 三者描边 2px、圆角 2px、字号 16px 一致

#### Scenario: 类型色不进入组件 API

- **WHEN** 模型配置页需要四种模型类型色
- **THEN** 由外层类设置 `--comp-chip-accent`，`ControlChip` 的 props 中不出现颜色或类型字段

### Requirement: ControlSearch 与 ControlSelect 契约

搜索与下拉组件 MUST 以 `control-search` / `control-select` 为唯一皮肤来源，MUST 支持 `v-model`、`clearable` 与 `sm / md / full` 三档宽度；搜索组件 SHALL 提供 `#prefix` 插槽与 `enter` 事件，MUST NOT 接管业务过滤逻辑。表单与弹窗内的输入 MUST 继续使用 `sketch-kit`，MUST NOT 使用这两个组件。

#### Scenario: 列表页搜索统一

- **WHEN** 在 `/bugs`、`/reports`、`/devices`、`/ops/*` 聚焦搜索框
- **THEN** 四页描边、圆角、内文字号一致，且都支持清空

#### Scenario: 表单域保持手稿风

- **WHEN** 打开任一抽屉或弹窗表单
- **THEN** 其中的输入仍为虚线手稿皮肤，未替换为 `ControlSearch`

### Requirement: ControlSeg 契约

分段组件 MUST 用于互斥小分段（每页条数、状态切换），选中态 MUST 可辨且只有一项选中；MUST 支持 `v-model` 与 `items`，MUST NOT 用于导航或标签筛选（后者归 `FilterTabs`）。

#### Scenario: 每页条数切换

- **WHEN** 在列表页切换「10 / 20 / 50」
- **THEN** 只有一项处于选中态，切换后回到第 1 页

### Requirement: 组件登记、看板与门禁

每个池组件 MUST 登记在 `frontend/tests/controls.manifest.json` 的 `components` 段（文件、依赖的类、允许的 props、状态）。门禁 MUST 校验：页面使用未登记组件、组件内出现几何字面量、使用组件的页面再声明同类私有类，均失败。系统 MUST 提供 dev-only 看板 `/dev/controls` 渲染全部变体，生产构建 MUST NOT 注册该路由。

#### Scenario: 未登记组件被拦

- **WHEN** 页面引入未登记在 manifest 的控件组件
- **THEN** `npm run lint:styles` 批 7 失败并指出文件

#### Scenario: 看板只在开发环境存在

- **WHEN** 生产构建后访问 `/dev/controls`
- **THEN** 路由不存在（回退到 404 / 首页）

### Requirement: 迁移与退役边界

列表页的搜索、筛选、分页、工具条键与语义标签 MUST 逐步迁移到池组件；`DoodleBtn` MUST NOT 在列表页新增，只保留在表单、弹窗与空态。页面私有控件类 MUST 只降不增。`ai-assistant` 在并发重构落地前 MUST NOT 纳入本变更迁移；`doc-tag` 作为 section 标题装饰、`chat-composer__chip` 作为附件标签，MUST NOT 并入 `ControlChip`。

#### Scenario: 列表页不再新增旧按键

- **WHEN** 检索列表页新增的 `DoodleBtn`
- **THEN** 数量为 0（既有用法按批次迁移，只减不增）

#### Scenario: 排除项保持原状

- **WHEN** 查看 section 标题的 `doc-tag` 与附件标签
- **THEN** 两者仍使用各自既有样式，未被替换为 `ControlChip`
