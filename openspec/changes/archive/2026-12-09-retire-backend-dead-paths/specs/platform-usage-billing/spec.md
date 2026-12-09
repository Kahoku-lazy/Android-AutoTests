## ADDED Requirements

### Requirement: 任务费用不写小时表

一次任务产生的模型用量 MUST 只写入用量账本。系统 MUST NOT 再写入 `task_usage_hourly`。任务详情与看板展示的费用 MUST 来自账本或由账本汇总回写的任务费用列，MUST NOT 依赖已删除的小时表。计价公式、币种与精度保持不变。

#### Scenario: 任务结束后费用仍可读

- **WHEN** 一条任务完成并产生已计价用量
- **THEN** 用量账本含该任务的费用行
- **AND** 不存在对该任务的小时用量写入

#### Scenario: 删除小时表不改变单价

- **WHEN** 同一组 token 在变更前后按同一模型计价
- **THEN** 人民币费用到小数点后 8 位保持一致
