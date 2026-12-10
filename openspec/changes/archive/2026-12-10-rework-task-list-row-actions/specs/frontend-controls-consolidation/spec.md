## MODIFIED Requirements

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
