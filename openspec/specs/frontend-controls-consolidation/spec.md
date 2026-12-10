# frontend-controls-consolidation Specification

## Purpose

约束前端按键、表格、标签、输入、分页、分段、页签与卡片的皮肤来源、组件目录和未引用代码清理，避免同类控件多套实现与死代码回流。

## Requirements

### Requirement: 控件皮肤单一来源

同类控件 MUST 只有一套共享皮肤来源：按键使用 `control-key` 或 `DoodleBtn`，标签使用 `ControlChip`，表格使用 `AppTable` 的 `skin` 变体，分段使用 `ControlSeg`，页签使用 `FilterTabs`。模块 MUST NOT 新增同类私有皮肤类；已有私有实现 MUST 只减不增。

`control-key` MUST 提供三档语义色：`--primary`（主操作，蓝）、`--success`（成功/查看，绿）、`--danger`（危险，红）。三档 MUST 只改描边、前景与悬浮底色，MUST NOT 改几何。颜色 MUST 引用平台既有彩笔令牌（蓝 `--color-blue-53-s53-fill-ui`、绿 `--color-green-33-s46-fill-ui`），MUST NOT 为某页新增色值或私有色调。

#### Scenario: 新增列表页按键

- **WHEN** 列表页工具条需要一个主操作键
- **THEN** 使用原生 `<button class="control-key control-key--primary">`，不新增 `xx-btn` 私有类

#### Scenario: 行内图标键取语义色

- **WHEN** 行内需要一个重新执行键与一个报告键
- **THEN** 分别使用 `control-key--icon control-key--primary` 与 `control-key--icon control-key--success`
- **AND** 两者都带可读名，不靠颜色区分语义

#### Scenario: 状态标签统一走 ControlChip

- **WHEN** 页面需要展示启用/停用、通过/失败、任务状态、评测状态等语义标签
- **THEN** 使用 `ControlChip` 的 `tone` 五档，不再新增状态胶囊私有类

#### Scenario: 表格使用共享皮肤

- **WHEN** 页面需要表格
- **THEN** 使用 `AppTable` 并通过 `skin` 选择 `paper` / `flat` 变体，模块样式不得重定义表头、行高、单元格内边距等基础几何

### Requirement: 组件目录完整

`/dev/controls` MUST 渲染全部共享控件组件与主要变体：按键（`control-key` 全变体、`DoodleBtn`）、表格（`AppTable` 两种 `skin`）、标签（`ControlChip` 五档 tone）、输入（`ControlSearch` / `ControlSelect` 三档宽度）、分页、分段、页签、卡片（`AppCard` / `KpiCard` / `SketchCard`）与 patterns。生产构建 MUST NOT 注册该路由。

#### Scenario: 看板覆盖全部控件

- **WHEN** 打开 `/dev/controls`
- **THEN** 按键、表格、标签、输入、分页、分段、页签、卡片八个分区都有可交互示例

#### Scenario: 生产构建无看板路由

- **WHEN** 执行生产构建后访问 `/dev/controls`
- **THEN** 路由不存在并回退到 404

### Requirement: 未引用代码清理

共享组件 MUST 至少被一个页面或组件引用；CSS 文件 MUST 被 `<style src>`、`@import` 或脚本 import 引用；CSS 类 MUST 至少被模板、脚本或动态类名模式引用，或在例外清单中登记。仓库 MUST NOT 保留孤立 CSS 文件与 0 引用共享组件。

#### Scenario: 删除 0 引用组件

- **WHEN** 组件在全仓既无 import 也无模板标签
- **THEN** 删除该组件文件，门禁通过

#### Scenario: 阻断孤立 CSS

- **WHEN** 新增 `.style.css` 但没有任何 `.vue` 通过 `<style src>` 引用
- **THEN** `lint:styles` 失败并指出文件

### Requirement: 令牌引用完整

令牌 MUST 被 `var()`、`getPropertyValue()` 或已登记的动态消费方式引用；未被引用的令牌 MUST 进入确认清单，确认无消费后删除，不得长期保留。

#### Scenario: 新增令牌有消费

- **WHEN** 在 `visual-materials.css` 或模块令牌中新增变量
- **THEN** 至少一个样式或脚本消费该变量，令牌检查通过

#### Scenario: 遗留令牌清理

- **WHEN** 令牌在全仓无 `var()` 引用且确认无动态消费
- **THEN** 删除该令牌定义，不保留别名
