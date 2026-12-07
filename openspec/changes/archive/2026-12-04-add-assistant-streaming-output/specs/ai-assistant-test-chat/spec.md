## ADDED Requirements

### Requirement: 对话运行中展示增量输出

每轮运行 MUST 将文本增量、思考增量、工具状态与结束状态按 `seq` 追加到该轮报告目录的 `stream.jsonl`。系统 MUST 提供按 `after` 游标读取新增行的接口，并 MUST 复用会话归属校验。会话台在 `running` 时 MUST 增量展示助手草稿消息，MUST 在结束后用最终消息替换；流缺失 MUST 回退到整段轮询，MUST NOT 让对话失败。

#### Scenario: 运行中逐段显示

- **WHEN** 助手正在运行并持续产生文本增量
- **THEN** 会话台显示「正在输出」草稿消息
- **AND** 文本随游标逐步追加

#### Scenario: 完成后替换

- **WHEN** 流返回 `done`
- **THEN** 会话台停止流轮询
- **AND** 用最终消息替换草稿

#### Scenario: 流不可用回退

- **WHEN** 流文件尚未生成或不可读
- **THEN** 接口返回空行
- **AND** 会话台继续用整段轮询，不报错
