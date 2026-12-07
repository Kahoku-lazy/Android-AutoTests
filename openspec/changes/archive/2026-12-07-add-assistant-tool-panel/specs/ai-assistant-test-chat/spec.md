## ADDED Requirements

### Requirement: 工具调用可折叠展示

助手消息 MUST 返回该轮工具调用列表；前端 MUST 用默认收起的「工具调用」折叠面板展示，运行中 MUST 实时更新工具状态。工具状态 MUST 至少区分调用中、已完成、失败；无工具事件时 MUST NOT 渲染面板。

#### Scenario: 完成后回看工具

- **WHEN** 一轮回复调用了工具并完成
- **THEN** 消息旁出现「工具调用」折叠面板
- **AND** 展开后显示工具名与结果状态

#### Scenario: 运行中更新

- **WHEN** 流返回工具 start 与 success
- **THEN** 实时面板先显示调用中
- **AND** 收到结果后显示已完成
