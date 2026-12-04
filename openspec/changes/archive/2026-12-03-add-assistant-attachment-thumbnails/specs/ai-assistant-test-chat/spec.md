## ADDED Requirements

### Requirement: 消息图片附件显示缩略图

助手或用户消息中的图片附件 MUST 显示缩略图，MUST 支持点击预览；文档附件 MUST 继续显示文件名。缩略图 MUST 懒渲染，MUST NOT 在消息未进入视口时解码全部图片。

#### Scenario: 图片消息

- **WHEN** 会话加载一条带图片附件的消息
- **THEN** 显示 96×96 缩略图
- **AND** 点击可预览大图

#### Scenario: 文档消息

- **WHEN** 消息附件是文档
- **THEN** 仍显示文件名
- **AND** 不创建图片元素
