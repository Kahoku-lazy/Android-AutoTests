# frontend-overlay-theme Specification

## Purpose

统一平台全部覆盖层（弹窗、抽屉、确认框与浮层）的视觉皮肤：白面、蓝线、12px 圆角与柔和投影，让 6 个共享壳与 popper / toast 在蓝白主色下保持同一套外观、控件状态与语义色点。

## Requirements

### Requirement: Overlay surfaces use the blue-white skin

所有覆盖层（`el-dialog`、`el-drawer`、`ElMessageBox`）的外观 SHALL 由「蓝白清爽」皮肤决定：面 MUST 为 `--color-white`，描边 MUST 为 1px `--color-blue-82`，圆角 MUST 为 12px，阴影 MUST 为 `0 14px 36px rgba(70, 96, 198, 0.16)` 的柔和投影。上述五件事 MUST 只通过 `--comp-dialog-surface`、`--comp-dialog-line`、`--comp-dialog-radius`、`--comp-overlay-shadow` 令牌取值，模块与模板组件 SHALL NOT 直接书写色值、圆角或阴影。

#### Scenario: Every blocking overlay shares one surface treatment

- **WHEN** 打开任一表单弹窗、提示弹窗、确认弹窗、侧滑抽屉或 `ElMessageBox`
- **THEN** 其背景为白色、描边为 `--color-blue-82`、圆角为 12px、阴影为 36px 模糊的柔和投影
- **AND** 这四项的计算值与其余覆盖层完全一致

#### Scenario: Surface comes from tokens only

- **WHEN** 审查 `frontend/src` 内任一覆盖层相关样式
- **THEN** 背景、描边、圆角、阴影四项均引用 `--comp-*` 令牌
- **AND** 模块目录内不存在覆盖层的色值字面量

### Requirement: Primary and danger actions are visually separated

覆盖层底部 SHALL 只有三族按钮：主行动（`--color-blue-53` 实心、文字取 `--color-white`）、次行动（白底、`--color-blue-82` 描边、`--color-blue-42` 文字）、危险行动（`--color-red-46` 实心、悬停 `--color-red-29`）。任一 footer MUST 至多出现一个主行动或一个危险行动；`danger` 语义的确认 MUST 使用危险按钮，`content` 语义的提交 MUST 使用主行动按钮。调用方 SHALL NOT 指定按钮颜色类名。

#### Scenario: Footer has one primary action

- **WHEN** 打开任一表单或提示弹窗
- **THEN** footer 内最多一个蓝色实心按钮，其余为白底次按钮
- **AND** 不存在两个并列的实心按钮

#### Scenario: Danger confirm uses the red action

- **WHEN** 触发 `severity: "danger"` 的确认
- **THEN** 确认按钮为红色实心、悬停加深
- **AND** 同一 footer 的取消按钮为白底次按钮

### Requirement: Overlay typography has exactly two sizes

覆盖层内文字 SHALL 只使用两档字号：标题 18px / 字重 800，其余（正文、表单标签、辅助说明、按钮、输入值）14px / 字重 400–800。任何覆盖层 SHALL NOT 出现小于 14px 的文字；层级 MUST 通过字重与颜色（`--app-text-primary` / `--app-text-secondary`）表达，不得通过缩小字号表达。

#### Scenario: No undersized text in overlays

- **WHEN** 检查任一覆盖层内的计算结果字号
- **THEN** 最小字号为 14px
- **AND** 标题为 18px、字重 800

#### Scenario: Secondary information degrades by color

- **WHEN** 弹窗需要展示辅助说明或占位提示
- **THEN** 其字号仍为 14px，颜色取 `--app-text-secondary` 或占位色
- **AND** 不出现 12px 及以下字号

### Requirement: Form controls inside overlays define five states

覆盖层内的输入框、下拉框与复选框 SHALL 定义默认、悬停、聚焦、错误、禁用五个状态：默认描边 `--color-blue-82`；聚焦描边 `--color-blue-68` 且外环 3px `--color-blue-89`；错误描边 `--color-red-46` 且外环同色系浅色；禁用文字取 `--app-text-disabled`、底色取 `--comp-dialog-foot`。控件的圆角 MUST 为 8px、最小高度 MUST 为 36px。

#### Scenario: Focus ring is visible and consistent

- **WHEN** 覆盖层内任一输入框或下拉获得焦点
- **THEN** 描边变为 `--color-blue-68`，外环为 3px 的 `--color-blue-89`
- **AND** 外环不影响布局宽度

#### Scenario: Error state is distinguishable without color alone

- **WHEN** 字段校验失败
- **THEN** 描边变红并显示错误文案
- **AND** 错误文案自身的文字说明足以定位问题，不依赖颜色区分

### Requirement: Each overlay carries one semantic accent

覆盖层标题左侧 SHALL 有一个 8px 的语义色点，颜色取值只能来自模块色或语义色（`--c-ai`、`--c-task`、`--c-workflow`、`--c-device`、`--c-case`、`--comp-btn-danger-bg`），用于表达浮层归属或后果等级。除该色点外，覆盖层外壳 SHALL 保持中性（白面 + 蓝线），SHALL NOT 用大面积色块表达语义。

#### Scenario: Accent dot reflects overlay intent

- **WHEN** 打开任一覆盖层
- **THEN** 标题左侧有一个 8px 色点
- **AND** 其颜色对应浮层的语义或所属模块

#### Scenario: Accent is not used as a large fill

- **WHEN** 审查覆盖层头部与正文背景
- **THEN** 头部与正文均为白色或页脚浅色
- **AND** 不存在以语义色铺满的区域

### Requirement: Non-blocking layers share the overlay skin

tooltip、popover、dropdown 面板与 select 下拉 SHALL 与阻塞层共用同一套面与描边：背景 `--comp-popper-bg`（白）、描边 `--comp-popper-border`、圆角 8px、阴影 `--comp-overlay-shadow`；toast（`ElMessage`）SHALL 同样使用白面与蓝线，并保留语义色的成功 / 失败 / 警告图标。四者 SHALL NOT 回落到 Element Plus 出厂配色。

#### Scenario: Popper matches dialog surface

- **WHEN** 打开任一 tooltip、popover、dropdown 或 select 面板
- **THEN** 其背景为白色、描边为 `--color-blue-82`、圆角为 8px
- **AND** 不存在 Element Plus 默认的白色阴影或蓝色悬停

#### Scenario: Toast keeps semantic icons

- **WHEN** 出现成功、失败或警告 toast
- **THEN** 背景与描边符合蓝白皮肤
- **AND** 图标颜色仍为对应的语义色

### Requirement: Overlay theming stays centralized and gated

覆盖层的颜色、圆角、阴影与控件状态 SHALL 只声明在 `frontend/src/shared/styles/tokens.css` 与 `frontend/src/style.css`。模块目录、模板组件的 `<style>` SHALL NOT 覆写覆盖层皮肤，也不得新增 `:global(.el-*)` 选择器。`npm run lint:styles`、`npm run lint:overlay`、`npm run lint:float` 三条门禁 MUST 在换皮后保持通过。

#### Scenario: No module-level overrides

- **WHEN** 检索 `frontend/src/modules` 与 `frontend/src/views`
- **THEN** 不存在 `.el-dialog`、`.el-drawer`、`.el-message-box`、`.el-popper` 的自定义规则
- **AND** 不存在弹层色值字面量

#### Scenario: Gates still pass after reskin

- **WHEN** 执行三条门禁
- **THEN** `lint:styles` 的令牌登记、字面量检查与字号检查全部通过
- **AND** `lint:overlay` 与 `lint:float` 仍报告单一实现
