## ADDED Requirements

### Requirement: 任务执行受全局并发上限约束

系统 SHALL 限制同时处于 `running` 状态的任务总数不超过配置项 `TASK_MAX_CONCURRENT` 的值，该配置 MUST 通过环境变量配置，默认值为 4；配置值小于 1 时 MUST 按 1 处理。达到上限时，新的任务 MUST 保持 `pending`，MUST NOT 被置为 `running`。任一任务进入终态、工作线程释放设备、取消兜底或删除排队任务后，系统 MUST 立即尝试按设备最早 `pending` 顺序和无设备任务规则拉起可执行的 `pending` 任务。

#### Scenario: 容量已满时跨设备任务保持排队

- **WHEN** `TASK_MAX_CONCURRENT=1`，设备 A 上有一条 running 任务，设备 B 上有一条 pending 任务
- **THEN** 设备 B 的任务保持 pending
- **AND** 同时处于 running 的任务总数不超过 1

#### Scenario: 任务结束后跨设备补位

- **WHEN** 上述设备 A 的任务进入 completed，且设备 B 仍有 pending 任务
- **THEN** 设备 B 最早创建的 pending 任务被拉起为 running

#### Scenario: 同设备 FIFO 不因并发上限改变

- **WHEN** 设备 A 上有一条 running 任务和两条按创建顺序排列的 pending 任务，且容量允许执行下一条
- **THEN** 先拉起的仍是创建时间最早的那条 pending 任务
- **AND** 后一条继续 pending 直到前一条结束后再按 FIFO 拉起

#### Scenario: 无设备任务也能补位

- **WHEN** 全局容量由设备任务释放，且存在无设备 serial 的 pending 任务
- **THEN** 最早的无设备 pending 任务被拉起为 running

#### Scenario: 配置值小于 1 按 1 处理

- **WHEN** `TASK_MAX_CONCURRENT=0`
- **THEN** 同时处于 running 的任务总数不超过 1
