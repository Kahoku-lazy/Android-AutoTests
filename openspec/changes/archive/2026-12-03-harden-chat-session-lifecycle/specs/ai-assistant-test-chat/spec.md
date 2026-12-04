## ADDED Requirements

### Requirement: 关闭对话栏保留记录且默认不出现在列表

关闭 MUST 只影响列表可见性，MUST NOT 删除消息、附件或报告。关闭时若存在运行中轮次，系统 MUST 先取消该轮。关闭后对话栏 MUST 记录关闭时间；默认列表 MUST NOT 返回已关闭对话栏，显式请求 `include_closed=1` 时 MAY 返回。按 `thread_id` 读取已关闭对话栏 MUST 仍返回其历史。

#### Scenario: 关闭运行中的对话栏

- **WHEN** 用户关闭一个正在运行的对话栏
- **THEN** 该轮被取消
- **AND** 对话栏记录关闭时间
- **AND** 消息与附件仍保留

#### Scenario: 默认列表隐藏已关闭

- **WHEN** 用户列出对话栏且未请求包含已关闭
- **THEN** 结果不包含已关闭对话栏
- **AND** 显式 `include_closed=1` 时可以看到

#### Scenario: 已关闭栏仍可读历史

- **WHEN** 用户按 `thread_id` 读取一个已关闭对话栏
- **THEN** 返回其消息与状态
- **AND** 不因关闭而 404

### Requirement: 删除对话栏清理报告且运行中删除不留孤儿

删除 MUST 删除对话栏、消息、附件记录与附件文件，并 MUST 清理该栏的报告/日志目录。若删除发生在轮次运行中，本轮收尾 MUST NOT 在已删除的对话栏下重新创建报告目录。

#### Scenario: 删除带报告的对话栏

- **WHEN** 用户删除一个已有报告目录的对话栏
- **THEN** 对话栏与消息被删除
- **AND** 该栏报告目录不再存在

#### Scenario: 运行中删除

- **WHEN** 用户在一个轮次运行中删除对话栏
- **THEN** 该轮被取消
- **AND** 本轮收尾后不留下该栏的新报告目录

### Requirement: 失联的运行中轮次在读取时被标记中断

读取对话栏详情时，若其状态为 `running` 且心跳超过判定阈值，系统 MUST 将该栏标记为 `interrupted`，MUST NOT 自动续跑。心跳仍在阈值内、或由其他实例正常心跳的轮次 MUST NOT 被标记。判定 MUST 幂等。

#### Scenario: 心跳超时后就地中断

- **WHEN** 客户端读取一个 `running` 且心跳已超时的对话栏
- **THEN** 返回状态为 `interrupted`
- **AND** 数据库中的状态同步更新

#### Scenario: 新鲜心跳不误杀

- **WHEN** 客户端读取一个 `running` 且心跳仍新鲜的对话栏
- **THEN** 状态保持 `running`
- **AND** 不产生新的模型调用

#### Scenario: 重复读取幂等

- **WHEN** 连续两次读取同一个已中断的对话栏
- **THEN** 第二次不改变状态
