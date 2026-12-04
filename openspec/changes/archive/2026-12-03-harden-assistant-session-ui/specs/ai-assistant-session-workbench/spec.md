## ADDED Requirements

### Requirement: 会话台隔离草稿与乱序响应

每个会话 MUST 独立保存输入草稿与待发附件；切换会话 MUST 恢复目标会话的草稿，MUST NOT 把上一会话的草稿带入。发送后 MUST 只清当前会话。轮询与上翻请求 MUST 带会话世代/请求版本；切换会话后旧响应 MUST NOT 回写消息、状态或错误。上翻更早消息后 MUST 保持原滚动锚点。

#### Scenario: 切回恢复草稿

- **WHEN** 用户在会话 A 输入草稿，切到 B 再切回 A
- **THEN** A 的草稿仍在
- **AND** B 显示自己的草稿而不是 A 的

#### Scenario: 旧响应不回写

- **WHEN** 会话 A 的轮询未返回时用户切到 B
- **THEN** A 的响应返回后不写入 B 的消息或错误

#### Scenario: 上翻不跳顶

- **WHEN** 用户上翻更早消息
- **THEN** 新消息拼在前面
- **AND** 视口仍停在原阅读位置
