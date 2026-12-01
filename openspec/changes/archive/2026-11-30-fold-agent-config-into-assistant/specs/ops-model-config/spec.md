## REMOVED Requirements

### Requirement: 向量模型不得绑定 Agent 配置
**Reason**: Agent 配置不再作为独立实体存在，模型绑定对象改为助手。
**Migration**: 由下方“向量模型不得绑定助手模型”承接。

## ADDED Requirements

### Requirement: 向量模型不得绑定助手模型

模型类型为向量的配置 MUST NOT 出现在助手配置的模型下拉中，也 MUST NOT 被评测触发当作聊天模型选择。直接提交该配置作为助手的模型时 MUST 被拒绝且不落库。

#### Scenario: 助手下拉不含向量模型

- **WHEN** 作者打开助手配置的模型下拉，且平台同时存在聊天模型与向量模型
- **THEN** 下拉只含聊天模型

#### Scenario: 强行绑定被拒绝

- **WHEN** 请求把一条助手的模型改为向量类型
- **THEN** 返回可读错误
- **AND** 该助手仍绑定原来的模型
