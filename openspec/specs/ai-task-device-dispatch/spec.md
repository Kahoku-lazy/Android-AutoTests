# ai-task-device-dispatch Specification

## Purpose

按已解析的设备 serial 调度平台小助手任务：同一设备上的任务先进先出排队，不同设备上的任务可以同时执行，避免多任务抢同一台设备。

## Requirements

### Requirement: 同设备串行异设备并行
系统 SHALL 以任务记录上已解析的 `device_serial` 为调度键。当某设备已有状态为 running 的任务时，新提交到该设备的任务 MUST 保持 pending 并按创建时间先进先出等待。当两台任务的设备 serial 不同时，系统 SHALL 允许二者同时为 running。系统 MUST NOT 在同一设备上并行启动两条 running 任务。

#### Scenario: 同设备第二条任务排队
- **WHEN** 设备 A 上已有一条 running 任务，用户再提交一条指定设备 A 的任务
- **THEN** 新任务状态为 pending，且在先任务进入 completed 或 failed 之前不得变为 running

#### Scenario: 异设备可以并行
- **WHEN** 设备 A 上有一条 running 任务，用户提交一条指定设备 B 的任务且 B 上没有 running 任务
- **THEN** 指定设备 B 的任务可以立即变为 running

#### Scenario: 前序结束后拉起排队任务
- **WHEN** 设备 A 上 running 任务进入 completed 或 failed，且该设备仍有 pending 任务
- **THEN** 系统按创建时间最早者将该 pending 任务变为 running 并开始执行

### Requirement: 提交时固化设备 serial
系统 SHALL 在创建任务时写入最终调度用的设备 serial。用户留空设备时 MUST 解析当时第一台在线设备并写入；解析失败 MUST 不创建任务。后续调度 MUST 使用落库 serial，MUST NOT 在排队唤醒时再次改写为「当时第一台在线设备」。

#### Scenario: 留空设备写入解析结果
- **WHEN** 用户提交时未选设备且存在在线设备
- **THEN** 任务记录的设备 serial 等于提交时刻解析到的那台设备，调度按该 serial 排队

### Requirement: 重启后遗留任务记为中断并恢复排队
系统 SHALL 在服务进程启动时把遗留的 running 任务标记为 `interrupted`（已中断），MUST NOT 标记为 `failed`；恢复 MUST 写入中断说明与 `finished_at`，MUST 用该任务的模型调用事件合计回写 `cost_total`，然后按设备尝试启动各设备上最早的 pending 任务。

#### Scenario: 重启后遗留 running 变为已中断并拉起 pending
- **WHEN** 服务重启时某设备存在一条遗留 running 与一条 pending
- **THEN** 遗留 running 落 interrupted，`result` 说明服务重启导致中断
- **AND** 该 pending 可被调度为 running

### Requirement: 关闭任务不提前释放设备槽

用户关闭运行中的任务时，系统 MUST NOT 在关闭动作中拉起该设备上排队中的 `pending` 任务。设备槽的放行 MUST 发生在执行该任务的工作线程退出之后，由工作线程统一触发。若工作线程在 60 秒内仍未退出，系统 MUST 记录一条可见的告警事件并强制放行，MUST NOT 让该设备永久不可用。

#### Scenario: 关闭时同设备有排队任务

- **WHEN** 设备 A 上有一条 `running` 任务正在被关闭，且该设备还有一条 `pending` 任务
- **THEN** `pending` 任务在旧工作线程退出之前保持 `pending`
- **AND** 旧工作线程退出后，该 `pending` 任务被拉起为 `running`

#### Scenario: 工作线程超时未退出

- **WHEN** 任务被关闭后工作线程超过 60 秒仍未退出
- **THEN** 系统记录一条告警事件，并强制放行该设备的排队任务
- **AND** 设备不会因为该线程而永久无法接新任务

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
