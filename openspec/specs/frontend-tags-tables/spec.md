# frontend-tags-tables Specification

## Purpose

约束全站标签为类型/状态两种形态、3+4 个语义槽位，非标签元素拆为四个原子，表格只保留一种扁平皮肤，阻止私有变体再次累积。

## Requirements

### Requirement: 标签两种形态

标签 MUST 只有 `type`（方角）与 `status`（胶囊）两种形态。`type` MUST 使用 1px 同色描边、同色文字、7% 同色底；`status` MUST 使用 1px 深色描边、13% 同色底，可选圆点。两者 MUST NOT 使用渐变、投影或第二个字号。

#### Scenario: 分类标签

- **WHEN** 页面展示 BUG 分类、任务类型、来源、连接方式或优先级
- **THEN** 使用 `ControlChip variant="type"`，方角、无圆点

#### Scenario: 状态标签

- **WHEN** 页面展示执行中、通过、失败、待确认、启用/停用
- **THEN** 使用 `ControlChip variant="status"`，胶囊；实时状态可带圆点

### Requirement: 3+4 语义色

类型 MUST 只使用蓝 / 琥珀 / 墨三档；状态 MUST 只使用蓝（执行中）/ 绿（成功）/ 琥珀（待处理）/ 红（失败）四档，中性状态复用墨。系统 MUST NOT 为类型新增绿/红，也 MUST NOT 为状态新增第二套蓝。

#### Scenario: 类型没有红绿

- **WHEN** 类型标签需要表达「平台错误」
- **THEN** 使用琥珀而不是红色；红色只属于状态

### Requirement: 私有标签清零

模块 MUST NOT 定义 `-(chip|badge|tag|pill)` 私有类。现有 20 个类 MUST 迁移到 `ControlChip` 或四个非标签原子，迁移后删除旧类。`act-pill` MUST 改为小号普通按键。

#### Scenario: 新增标签

- **WHEN** 页面需要一个新的标签语义
- **THEN** 复用 `ControlChip` 的 variant/tone，不新增类

### Requirement: 非标签原子

附件、区块装饰、状态点 MUST 使用独立原子：`AttachmentChip`、`SectionTag`、`StatusDot`，不得复用标签形态。计数不是标签：没有独立计数徽标场景时 MUST NOT 新建组件，计数继续由所在容器（如页签计数）承载。

#### Scenario: 附件

- **WHEN** 对话消息带可删除附件
- **THEN** 使用 `AttachmentChip`，不并入 `ControlChip`

### Requirement: 表格单一皮肤

表格 MUST 只使用 flat 皮肤；`AppTable` 默认 `skin="flat"`，页面 MUST NOT 使用 paper 皮肤或重定义表头/行高/单元格内边距。设备拖拽滚动、用例表头分组等行为可以保留。

#### Scenario: 报告列表

- **WHEN** 打开报告列表
- **THEN** 表头、行高、分割线与 BUG 单管理一致，无外阴影
