## ADDED Requirements

### Requirement: 思考过程在结果后可回看且默认折叠

助手消息 MUST 返回该轮思考过程；前端 MUST 用默认收起的折叠面板展示，用户展开后 MUST 能看到完整思考文本。运行中 MAY 实时展开思考；结果落库后 MUST 用消息上的思考面板接替，MUST NOT 直接丢失。

#### Scenario: 完成后回看

- **WHEN** 一轮助手回复完成并带思考过程
- **THEN** 消息旁出现「思考过程」折叠面板
- **AND** 默认收起，展开后显示思考文本

#### Scenario: 无思考

- **WHEN** 该轮没有思考事件
- **THEN** 不渲染思考面板
