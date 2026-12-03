## REMOVED Requirements

### Requirement: Dashboard execution chart uses agent task cards

**Reason**: 该需求约束的是「按创建日期分桶、成功/失败双柱」的旧执行图。新版块 03 的目标形态是按工作流聚合的「已完成 / 进行中」，旧图不再渲染。

**Migration**: 块 03 改为按工作流聚合的「已完成 / 进行中」柱状图，字段见本 delta 新增的「块 03 按工作流展示任务进度」；没有数据时按 `dashboard-visual-board` 的空态要求渲染空态。`charts.execution` 字段保留在响应中，但不再被任何视图消费。

### Requirement: Dashboard result panel lists agent task cards

**Reason**: 「任务执行结果」面板（成功 / 失败计数 + 最近任务列表）随趋势章节一起移除，页面不再有该面板。

**Migration**: 最近任务的浏览入口是任务清单页 `/tasks`，不再有仪表盘内的列表视图。`execution_summary` 与 `recent_tasks` 字段保留在响应中，其退役清理留待后续死数据清理流程。

### Requirement: 最近任务卡展示用例身份副行

**Reason**: 该需求约束的是已移除的「最近任务卡」行内排版（标题 + 用例身份副行），卡片不存在后无作用对象。

**Migration**: 用例身份文案的展示口径仍由 `ai-task-list` 在任务清单页约定，仪表盘不再承载。
## ADDED Requirements

### Requirement: 块 03 按工作流展示任务进度

统计接口的 charts.workflow_progress MUST 返回按工作流聚合的任务进度数组，元素含 workflow_id 对应的 
ame、done、unning。done MUST 只计状态为 completed 或 success 的任务，unning MUST 只计状态为 unning 或 pending 的任务；两者都 MUST 只统计工作流任务（ssistant_sop），MUST NOT 计入已退役的设备执行或用例编写任务。workflow_id 为空的任务 MUST NOT 进入该数组。数组 MUST 按 done 倒序，长度 MUST 不超过 6 条。
ame MUST 取工作流真名，查不到名称时 MUST 回退为可辨识的占位文案而不是空字符串。

块 03 主视图 SHALL 以柱状图呈现该数组：横轴为工作流名称，纵轴为任务数量，两条系列分别为「已完成」与「进行中」并带图例；数组为空时 MUST 渲染空态而不是空坐标轴。

#### Scenario: 按工作流分组统计

- **WHEN** 当前用户有三个工作流，分别有 42／31／18 条已完成与 5／2／3 条进行中任务
- **THEN** charts.workflow_progress 返回三条记录，done 与 unning 分别对应上述数字，按 done 倒序
- **AND** 块 03 的柱状图横轴为这三个工作流名称

#### Scenario: 不在工作流状态的任务不计入

- **WHEN** 某任务状态为 ailed 或 cancelled
- **THEN** 它既不进 done 也不进 unning

#### Scenario: 无工作流任务时给空态

- **WHEN** 当前用户没有关联工作流的任务
- **THEN** charts.workflow_progress 为空数组，块 03 渲染空态文案
- **AND** 页面不出现空白坐标轴
