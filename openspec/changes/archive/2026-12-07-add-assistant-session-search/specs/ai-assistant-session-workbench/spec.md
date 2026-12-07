## ADDED Requirements

### Requirement: 会话列表支持关键词搜索

会话列表接口 MUST 支持 `q`，匹配对话标题或助手显示名，MUST 继续按用户隔离。会话台 MUST 提供搜索输入并防抖刷新；搜索无结果时 MUST 显示空列表，MUST NOT 自动新建会话；清空搜索后 MUST 恢复完整列表。

#### Scenario: 按对话名搜索

- **WHEN** 用户输入对话标题关键词
- **THEN** 左栏只保留匹配的会话

#### Scenario: 按助手名搜索

- **WHEN** 用户输入助手显示名关键词
- **THEN** 使用该助手的会话被保留

#### Scenario: 无结果不新建

- **WHEN** 搜索没有匹配
- **THEN** 左栏为空
- **AND** 不创建新会话
