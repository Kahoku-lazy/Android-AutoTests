## ADDED Requirements

### Requirement: 助手回复按 Markdown 渲染

助手回复的消息 MUST 按 Markdown 渲染后展示：标题、无序与有序列表、表格、代码块、行内代码、引用与链接 MUST 呈现为对应排版，MUST NOT 把 `##`、`- `、`|` 这类标记原样显示成正文。用户自己发送的消息 MUST 保持纯文本展示（保留原始换行），MUST NOT 被当成 Markdown 解释。

渲染 MUST 关闭原始 HTML：消息里出现的 `<script>`、`<img onerror=...>` 等标签 MUST 以文本形式显示，MUST NOT 执行或注入。链接 MUST 在新窗口打开并带 `rel="noopener noreferrer"`；`javascript:` 之类危险协议 MUST 被丢弃。

气泡内的字号 MUST 走主题刻度（标题 24 / 20，正文 20，小标签 16），代码 MUST 使用等宽字体，表格过宽时 MUST 在气泡内横向滚动而不撑破对话区。

#### Scenario: 标题与列表成形

- **WHEN** 助手回复里包含 `## 范围与假设` 与 `- 覆盖对象：电源键`
- **THEN** 气泡里显示二级标题样式与项目符号列表
- **AND** 看不到 `##` 与开头的 `-`

#### Scenario: 表格与代码块

- **WHEN** 助手回复里包含 Markdown 表格与 ``` 代码块
- **THEN** 表格按行列表格渲染，代码块用等宽字体和浅底
- **AND** 表格过宽时只在气泡内横向滚动

#### Scenario: 原始 HTML 不执行

- **WHEN** 助手回复里包含 `<img src=x onerror=alert(1)>`
- **THEN** 气泡显示这段标签文本本身
- **AND** 不产生图片请求、不执行脚本

#### Scenario: 用户消息保持原样

- **WHEN** 用户发送 `# 开机需求` 这样带 `#` 的句子
- **THEN** 用户气泡按原文显示，换行保留
- **AND** 不渲染成标题

#### Scenario: 链接新窗口打开

- **WHEN** 助手回复里包含一个 `https://` 链接
- **THEN** 点击后在新窗口打开
- **AND** 该链接带 `rel="noopener noreferrer"`
