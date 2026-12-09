## ADDED Requirements

### Requirement: 提交任务只选择工作流

任务提交 MUST 以已发布工作流作为执行入口。请求 MUST 携带 `workflow_id`，MUST NOT 再要求或接受 `agent_id`。缺少工作流时，错误信息 MUST 说明要选择工作流，MUST NOT 再提示「请选择智能体」。

#### Scenario: 只带工作流可以提交

- **WHEN** 已登录用户提交任务，请求含已发布工作流的 `workflow_id` 且不含 `agent_id`
- **THEN** 系统创建任务并按该工作流调度

#### Scenario: 旧的智能体编号不能代替工作流

- **WHEN** 请求只携带 `agent_id`，没有 `workflow_id`
- **THEN** 系统拒绝创建任务
- **AND** 错误信息要求选择工作流
