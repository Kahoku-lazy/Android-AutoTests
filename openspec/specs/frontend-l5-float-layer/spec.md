# frontend-l5-float-layer Specification

## Purpose

定义非阻塞浮层（tooltip / popover / dropdown / select 下拉 / toast）的层级契约与外观来源：它们不挡页面、不抢焦点，全部共用一套纸面 popper 皮肤，tooltip 只有一种实现，并以此把它们与阻塞型弹窗彻底分开。

## Requirements

### Requirement: Non-blocking floats never block the page

非阻塞浮层（tooltip / popover / dropdown / select 下拉 / toast）MUST NOT 渲染全屏遮罩、MUST NOT 锁定页面滚动、MUST NOT 把焦点困在浮层内；打开期间用户 MUST 仍能操作页面其它区域。它们 SHALL NOT 承载需要用户确认的决策，也 SHALL NOT 承载多字段表单；出现这两类需求时 MUST 使用阻塞层（`ElMessageBox` / `el-dialog` / `el-drawer`）。

#### Scenario: Tooltip leaves the page interactive

- **WHEN** 用户把鼠标移到设备状态徽标上看到占用者提示
- **THEN** 页面不出现遮罩，鼠标移开提示即消失
- **AND** 提示出现期间滚动页面与点击其它行都不受影响

#### Scenario: Popover closes on outside click

- **WHEN** 用户点开用例表的「显示列」气泡并勾选一列
- **THEN** 点击气泡外部气泡关闭，页面其余操作照常
- **AND** 焦点不会被锁在气泡内

#### Scenario: Decisions never live in a tooltip or popover

- **WHEN** 某个「删除 / 注销 / 放弃草稿」的确认需求被提出
- **THEN** 它 MUST 落在阻塞层，不得用 tooltip、popover 或 dropdown 承载
- **AND** 该浮层出现遮罩与「取消 / 动作词」两个按钮

### Requirement: Every popper-based float shares one paper skin

所有基于 `.el-popper` 的浮层（tooltip、popover、dropdown 菜单、select 下拉）MUST 共用一套纸面皮肤，声明在 `frontend/src/style.css`：底色取 `--comp-popper-bg`、描边取 `--comp-popper-border`、圆角取 `--comp-popper-radius`、硬偏移影取 `--comp-popper-shadow`；箭头皮肤 MUST 与之同源。上述令牌 MUST 在 `tokens.css` 以 `--comp-<组件>-<场景>` 命名并引用已登记颜色原子。模块 SHALL NOT 用 `:global(.el-popper…)` 或 `popper-class` 私写边框 / 圆角 / 背景，`popper-class` 只 MAY 用于承载宽度与最大高度这类布局参数。

#### Scenario: Four float types look like one family

- **WHEN** 依次打开 tooltip、popover、dropdown 菜单与一个 select 下拉
- **THEN** 四者的底色、描边宽度、圆角与阴影方向一致
- **AND** 都不呈现 Element Plus 出厂的白色方框与浅灰描边

#### Scenario: Select dropdown joins the paper language

- **WHEN** 打开任一 `el-select` 的下拉面板
- **THEN** 面板底色为纸面色、描边为墨色、圆角与弹窗同源
- **AND** 面板不再使用 EP 出厂的 `#ffffff` 底与 `#e4e7ed` 描边

#### Scenario: Module-level popper skins are gone

- **WHEN** 检索 `frontend/src` 中的 `:global(.el-popper`
- **THEN** 命中数为 `0`
- **AND** 唯一皮肤声明位于 `frontend/src/style.css`

### Requirement: Tooltips have a single implementation

tooltip MUST 由共享组件 `frontend/src/shared/components/AppTooltip.vue`（基于 `el-tooltip`）提供；模块 MUST NOT 直接写 `<el-tooltip>`，也 MUST NOT 用原生 `title` 承载截断文本或图标按钮的提示。唯一例外是 `iframe` 的 `title` 等无视觉提示的可访问性属性，以及原生控件的 `title` 语义属性。图标按钮去掉 `title` 时 MUST 补 `aria-label`。

#### Scenario: Truncated text uses the shared tooltip

- **WHEN** 卡片标题、用例名、设备地址等文本被截断
- **THEN** 悬停提示由 `AppTooltip` 呈现
- **AND** 该元素上不再有原生 `title` 属性

#### Scenario: Icon buttons get an accessible name and a tooltip

- **WHEN** 检查「更多操作」「展开侧边栏」这类只有图标的按钮
- **THEN** 按钮带 `aria-label`，并由 `AppTooltip` 提供悬停提示
- **AND** 不出现「有 `title` 没有 `aria-label`」或相反的组合

#### Scenario: iframe keeps its title attribute

- **WHEN** 检索报告中用于承载渲染页的 `iframe`
- **THEN** 其 `title` 属性保留（可访问性语义，不产生视觉提示）
- **AND** 门禁不把它计为违规

### Requirement: Menu items keep the platform state colors

dropdown 菜单项与 select 选项的悬停、选中与禁用态 MUST 取自平台令牌：悬停底色取 `--app-highlight`、悬停文字取 `--app-text-primary`、选中项字重取 `--app-font-weight-heavy`、禁用文字取 `--app-text-disabled`。系统 SHALL NOT 回落到 Element Plus 出厂的蓝色悬停。

#### Scenario: Dropdown items hover in lime yellow

- **WHEN** 悬停设备行「更多操作」菜单里的「强制释放」
- **THEN** 菜单项底色为柠黄、文字为墨色
- **AND** 不出现 EP 默认的浅蓝底

#### Scenario: Selected and disabled items are distinguishable

- **WHEN** 打开一个已有选中值的 `el-select`
- **THEN** 选中项字重更重、与未选中项可区分
- **AND** 禁用项文字取禁用灰，悬停不变色

### Requirement: Float layer is gated

门禁 `npm run lint:float` MUST 检查三条：`frontend/src` 中除白名单（`iframe` 的 `title`、原生控件语义属性）外不得出现原生 `title` 提示；不得出现 `:global(.el-popper`；`<el-tooltip` 只允许出现在 `AppTooltip.vue`。任一违反 MUST 以非 0 退出并报出文件与行号。

#### Scenario: Gate blocks a native title

- **WHEN** 在任一模版里给 `<span>` 加上 `title="..."` 或 `:title="..."`
- **THEN** `npm run lint:float` 以非 0 退出并指出该文件与行号
- **AND** `python -m run check` 的 `float-usage` 项随之失败

#### Scenario: Gate blocks a private popper skin

- **WHEN** 某模块新增 `:global(.el-popper.foo) { border: … }`
- **THEN** `npm run lint:float` 以非 0 退出
- **AND** 报错指明「popper 皮肤只在 style.css 声明」

#### Scenario: Gate blocks a raw el-tooltip

- **WHEN** 某模块直接写 `<el-tooltip content="…">`
- **THEN** `npm run lint:float` 以非 0 退出
- **AND** 报错提示改用 `AppTooltip`
