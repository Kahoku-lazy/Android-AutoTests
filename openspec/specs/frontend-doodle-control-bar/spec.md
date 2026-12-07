# frontend-doodle-control-bar Specification

## Purpose
定义平台列表控制条的唯一共享样式契约：搜索框、工具条键、行内操作键、分页键与抽屉底部动作键的几何、配色与状态，由共享控制类与 `--comp-control-*` 令牌统一决定，页面只消费、不重写。目标是让同类控件在同一屏内不再并存多种皮肤，并让新页面按登记清单接入、由门禁守住。

## Requirements

### Requirement: 列表控制条是一层共享样式契约

平台的列表控制条（关键字搜索、工具条键、行内操作键、分页键、抽屉底部动作键）SHALL 复用 `shared/styles/controls.css` 提供的控制类，不得在页面样式里重复声明边宽、圆角、高度、图标尺寸与状态色。控制条只定义**外观与尺寸**，不接管行为：点击、二次确认、权限判定、可访问名仍由页面负责。

#### Scenario: 两个页面用同一套控制类

- **WHEN** 检查任一接入页面的搜索框与列表按键
- **THEN** 搜索框外层带 `control-search`，按键带 `control-key` 及其变体
- **AND** 页面自己的样式文件里不再出现 `border`、`border-radius`、`min-height` 的控制条几何声明

#### Scenario: 未接入页面不受影响

- **WHEN** 打开未接入控制条契约的页面
- **THEN** 该页按键与搜索框外观与变更前一致
- **AND** 不存在全局 `.control-*` 类被意外套用的元素

### Requirement: 控制条的几何与配色只由令牌决定

控制类的边宽、圆角、高度、图标尺寸、常态/悬停/聚焦/禁用状态与主操作配色 MUST 全部引用 `--comp-control-*` 令牌；消费侧 MUST NOT 写字面量。新增配色或尺寸 MUST 先登记到 `shared/styles/tokens.css`，再由控制类引用。

#### Scenario: 组件样式里没有控制条字面量

- **WHEN** 静态检查控制条相关样式
- **THEN** `controls.css` 与接入页面样式中的控制条声明只含 `var(--comp-control-*)`、`var(--app-*)`、`var(--color-*)` 与结构值（`0`、`100%`、`1fr`）
- **AND** `npm run lint:styles` 的令牌层外字面量命中为 0

#### Scenario: 模块换肤只覆盖令牌

- **WHEN** 某模块需要不同的主操作配色
- **THEN** 该模块只在自己的 `tokens/{module}.css` 覆盖 `--comp-control-*`
- **AND** 不新增私有控制类，也不在 `modules/**` 内声明令牌真值

### Requirement: 搜索框通过容器承接输入皮肤

关键字搜索 MUST 用 `.control-search` 包裹原生 `el-input`，由容器为 `.el-input__wrapper` 提供描边、圆角、底色与聚焦态；页面 MUST NOT 再为搜索输入写 `:deep(.el-input__wrapper)` 覆盖。禁用态 MUST 呈现浅底 + 次级文字，且搜索框宽度由页面自定。

#### Scenario: 聚焦与禁用可辨

- **WHEN** 聚焦搜索框或禁用搜索框
- **THEN** 聚焦时描边加深并保留 2px 外轮廓；禁用时底色变浅、文字为次级色
- **AND** 这两种状态都不需要页面额外写样式

#### Scenario: 日期区间复用同一外框

- **WHEN** 页面需要日期区间筛选
- **THEN** `el-date-picker` 的区间外层同样被 `.control-search` 包裹，描边、圆角、底色与关键字搜索一致
- **AND** 页面不再为日期区间单独写输入框几何

### Requirement: 按键分三种形态，图标键必须可读

控制条按键 MUST 只有三种形态：实线中性键（`control-key`）、填充主操作键（`control-key--primary`）、危险笔画键（`control-key--danger`）；图标键（`control-key--icon`）是中性键的尺寸变体，MUST 带 `aria-label` 与 `title`，MUST NOT 只靠图标传达语义。控制类 MUST NOT 叠加在 `DoodleBtn` 上——共享类压不过组件 scoped 样式，叠加会得到不可预测的混合皮肤。

#### Scenario: 图标键有可读名称

- **WHEN** 用键盘 Tab 聚焦行内编辑或删除键
- **THEN** 可访问名称为「编辑」「删除」
- **AND** 视觉上没有文字、尺寸为 30×30（翻页键为 34×34）

#### Scenario: 禁用态与可用态可区分

- **WHEN** 未勾选任何行时查看批量停用键
- **THEN** 该键描边转淡、底色变浅、文字为次级色
- **AND** 仍占据原位置，不因禁用而位移

### Requirement: 控制条与手稿表单的边界

实线控制类与 `sketch-kit` 的虚线皮肤 MUST 各守其位：控制条（列表工具条、行内、翻页、抽屉底部动作）用实线控制类；表单域（输入、字段、低权动作）继续用 `sketch-kit` 虚线。虚线 MUST 仍然只出现在 `shared/styles/sketched-kit.css` 与已登记白名单文件里。

#### Scenario: 抽屉底部动作不再走虚线

- **WHEN** 打开模型编辑抽屉
- **THEN** 底部「取消 / 保存」为实线控制键
- **AND** 抽屉内的输入框仍为虚线手稿皮肤
- **AND** `npm run lint:lines` 通过

#### Scenario: 不新增虚线文件

- **WHEN** 检查 `controls.css`
- **THEN** 文件中不出现 `dashed`
- **AND** 虚线白名单文件数不增加

### Requirement: 分段控件与按键同属控制条契约

类型 / 状态筛选一类的分段控件 MUST 通过 `FilterTabs` 的 `variant="solid"` 使用控制条皮肤，几何与状态 MUST 取自 `--comp-control-*` 与 `--comp-control-tabs-*` 令牌；未声明该变体的页面 MUST 保持原胶囊皮肤不变。选中态 MUST 用墨色描边 + 类型色淡底，未选中态 MUST 用浅灰描边 + 白底，两者高度一致。

#### Scenario: 控制条页面的分段控件是实线直角

- **WHEN** 打开使用 `variant="solid"` 的页面
- **THEN** 每个分段项为 2px 描边、3px 直角、34px 高
- **AND** 选中项描边为墨色、底色为类型色淡底；未选中项描边为浅灰、底色为白

#### Scenario: 其他页面仍用胶囊

- **WHEN** 打开未声明 `variant="solid"` 的页面
- **THEN** 分段控件仍为默认胶囊皮肤，外观与变更前一致

#### Scenario: 分段控件不新增文件级虚线

- **WHEN** 检查 `FilterTabs.vue` 与 `controls.css`
- **THEN** 两处都不出现 `dashed`
- **AND** 虚线白名单文件数不增加

### Requirement: 分页文案与翻页键同组

列表分页的页码文案 MUST 与翻页键同组、同基线；翻页键 MUST 为 `control-key--lg`（34×34）图标键，可读文案 MUST 由 `aria-label` 与 `title` 承载，只有一页时两键 MUST 同时置灰但仍可见。

#### Scenario: 翻页键尺寸与可读名

- **WHEN** 测量任一接入页面的翻页键
- **THEN** 键为 34×34、图标 20px、无文字
- **AND** 可读名称为「上一页」「下一页」

#### Scenario: 单页时两键置灰

- **WHEN** 列表只有一页
- **THEN** 两个翻页键都是禁用态（浅底 + 次级文字）且仍在原位

### Requirement: 控制条有清单、门禁与接入报告

控制条 MUST 由 `frontend/tests/controls.manifest.json` 登记：类名与允许的变体、接入文件与其 owner、验收日期。`npm run lint:styles` 的批 7 MUST 校验：使用控制类的 `.vue` 必须已登记；类名与变体必须在清单内；清单与 `controls.css` 的实现必须双向一致；带 `control-key--icon` / `control-key--lg` 的标签必须同时有 `aria-label` 与 `title`。`npm run report:controls` MUST 生成全站接入矩阵（模块 / 已登记文件 / 使用的控制类 / 私有键类数 / 文字翻页数 / sketch-kit 数）。

#### Scenario: 未登记就使用控制类会被拦

- **WHEN** 某页面在模板里写了 `control-key` 但未登记到 manifest
- **THEN** `npm run lint:styles` 批 7 失败并指出文件

#### Scenario: 清单与实现双向一致

- **WHEN** 在 `controls.css` 新增一个 `.control-*` 类但未登记，或清单登记了未实现的类
- **THEN** 批 7 失败

#### Scenario: 图标键缺可读名会被拦

- **WHEN** 图标键只有图标、没有 `aria-label` 或 `title`
- **THEN** 批 7 失败并指出文件

#### Scenario: 接入报告可生成

- **WHEN** 执行 `npm run report:controls`
- **THEN** 生成 `tests/reports/controls-report.md`，列出每个模块的接入状态与残留私有控件
