## MODIFIED Requirements

### Requirement: 任务统计口径单一实现

仪表盘的 `runs.active`、`runs.pending` 与 `ai_usage.task_count` MUST 由 `task_list` 模块的同一份任务统计实现产出，MUST NOT 在 `dashboard` 内另写一套按状态的计数。统计范围 MUST 是当前用户创建的 `assistant_sop` 任务。同一用户的同一批任务下，仪表盘与任务清单展示的任务总数、运行中数 MUST 相等。

#### Scenario: 两处数字一致

- **WHEN** 当前用户的同一批 `assistant_sop` 任务分别被仪表盘统计与任务清单统计
- **THEN** 两处的任务总数相等
- **AND** 运行中与排队数相等

#### Scenario: 状态口径不各自解释

- **WHEN** 一批任务里含 `completed`、`failed`、`interrupted`、`cancelled`、`running`、`pending` 六种状态
- **THEN** 「运行中」只计 `running`，「排队」只计 `pending`
- **AND** 两处实现对这些状态的归属没有分歧

#### Scenario: 其他用户的运行中任务不计入

- **WHEN** 另一用户有一条运行中的 `assistant_sop` 任务
- **THEN** 当前用户的 `runs.active` 不包含该任务
