## MODIFIED Requirements

### Requirement: Case KPI cards are one per case-manager project

仪表盘「平台概览」章节「测试用例」子区的用例项目卡 SHALL 为当前用户可见的每一个用例项目渲染一张 KPI 入口卡。卡片标题 SHALL 为项目名称，主数值 SHALL 为该项目对应用例表的行数（含 0）。主数值 MUST 取自项目 `library_kind` 对应的那一张用例表：自动化项目只计自动化表，功能项目只计功能表；MUST NOT 用两张用例表 JOIN 后求和。系统 MUST NOT 再以 Android用例、Web用例、API用例、功能业务（或语义等价的固定类型标签）作为该子区的入口卡。

#### Scenario: Projects render as case cards

- **WHEN** 当前用户拥有至少一个用例项目，且仪表盘统计已成功返回
- **THEN** 「平台概览」章节内「测试用例」子区出现与项目数量相同的入口卡
- **AND** 每张卡的标题为对应项目名称，主数值为该项目用例数
- **AND** 页面上不可见文案「Android用例」「Web用例」「功能业务」作为该子区入口卡标题

#### Scenario: Zero-case project still has a card

- **WHEN** 用户刚创建了一个尚无用例的项目，并再次打开或刷新仪表盘
- **THEN** 「测试用例」子区出现以该项目名称命名的入口卡，主数值为 0

#### Scenario: 两类用例并存时只计本项目类型表

- **WHEN** 某自动化项目下同时存在 3 条自动化用例与 5 条功能用例（历史数据或后台写入造成）
- **THEN** 该卡主数值为 3
- **AND** 主数值不是两张表行数的乘积，也不是两张表之和
