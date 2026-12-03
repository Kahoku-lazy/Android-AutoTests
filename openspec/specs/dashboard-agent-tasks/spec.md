# dashboard-agent-tasks Specification

## Purpose

定义仪表盘趋势第一行（柱状图与任务执行结果）必须反映平台小助手任务卡片；任务卡片列表已迁至独立任务清单页，字段与入口由 `ai-task-list` 约定。

## Requirements

### Requirement: 工作流进度图随静默刷新更新

按工作流聚合的任务进度图 MUST 在任何会改变该图数据的事件发生后、至多一个静默刷新周期内更新，MUST NOT 等到跨日刷新才更新。

#### Scenario: 跨天任务今天完成

- **WHEN** 昨天的任务在今天被标记为完成，工作流进度聚合值随之变化，而当日运行中任务数等其它统计字段不变
- **THEN** 下一次静默刷新后工作流进度图反映新的完成数量
- **AND** 无需用户手动刷新页面

#### Scenario: 工作流改名

- **WHEN** 某工作流被改名，只有工作流进度图的数据发生变化
- **THEN** 下一次静默刷新后图上的分类标签显示新名称

### Requirement: 块 03 按工作流展示任务进度

统计接口的 charts.workflow_progress MUST 返回按工作流聚合的任务进度数组，元素含 workflow_id 对应的 
ame、done、
unning。done MUST 只计状态为 completed 或 success 的任务，
unning MUST 只计状态为 
unning 或 pending 的任务；两者都 MUST 只统计工作流任务（ssistant_sop），MUST NOT 计入已退役的设备执行或用例编写任务。workflow_id 为空的任务 MUST NOT 进入该数组。数组 MUST 按 done 倒序，长度 MUST 不超过 6 条。
ame MUST 取工作流真名，查不到名称时 MUST 回退为可辨识的占位文案而不是空字符串。

块 03 主视图 SHALL 以柱状图呈现该数组：横轴为工作流名称，纵轴为任务数量，两条系列分别为「已完成」与「进行中」并带图例；数组为空时 MUST 渲染空态而不是空坐标轴。

#### Scenario: 按工作流分组统计

- **WHEN** 当前用户有三个工作流，分别有 42／31／18 条已完成与 5／2／3 条进行中任务
- **THEN** charts.workflow_progress 返回三条记录，done 与 
unning 分别对应上述数字，按 done 倒序
- **AND** 块 03 的柱状图横轴为这三个工作流名称

#### Scenario: 不在工作流状态的任务不计入

- **WHEN** 某任务状态为 ailed 或 cancelled
- **THEN** 它既不进 done 也不进 
unning

#### Scenario: 无工作流任务时给空态

- **WHEN** 当前用户没有关联工作流的任务
- **THEN** charts.workflow_progress 为空数组，块 03 渲染空态文案
- **AND** 页面不出现空白坐标轴
