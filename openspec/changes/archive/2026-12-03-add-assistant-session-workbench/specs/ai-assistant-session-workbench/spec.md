## Purpose

把平台助手的聊天模式做成真正的会话台：左栏管理会话窗口，右侧连续对话，可在同一会话里切换助手并查看按助手分组的运行报告。

## ADDED Requirements

### Requirement: 聊天模式是会话台而非助手网格

`/ai-assistant` 聊天模式 MUST 展示左侧会话窗口栏与右侧聊天区，MUST NOT 再以助手卡网格作为主内容。左栏 MUST 支持新建会话、切换会话与关闭会话；关闭 MUST 走关闭接口并保留历史。

#### Scenario: 新建会话

- **WHEN** 用户点击「新建对话」
- **THEN** 创建一个空会话并选中
- **AND** 左侧列表出现该窗口

#### Scenario: 关闭会话

- **WHEN** 用户关闭当前会话
- **THEN** 该会话从默认列表移除
- **AND** 若有其它会话则切到第一个

### Requirement: 同一会话可切换助手且历史连续

聊天区顶部 MUST 提供助手切换器；用户选择助手后，下一条发送 MUST 带该助手 `assistant_id`。切换 MUST NOT 清空已显示的消息。运行中 MUST 禁止切换助手，并提示先停止。

#### Scenario: 切换后继续发

- **WHEN** 会话里已有 A 的回复，用户切到 B 并发送
- **THEN** 请求带 B 的 `assistant_id`
- **AND** 消息流里 A 的历史仍保留
- **AND** 新回复标记为 B

#### Scenario: 运行中禁止切换

- **WHEN** 当前会话状态为 running
- **THEN** 助手切换器不可用
- **AND** 发送按钮不可用

### Requirement: 消息按助手显示身份与报告

每条助手消息 MUST 根据其 `assistant_id` 显示对应助手名与头像；报告入口 MUST 能按助手分组展示该会话的轮次，MUST NOT 把所有助手混成一组。

#### Scenario: 两条不同助手消息

- **WHEN** 同一会话先后有 A、B 的回复
- **THEN** 两条消息分别显示 A、B 的名称与头像
- **AND** 报告抽屉按 A、B 分组

### Requirement: 输入区支持附件与停止

聊天区 MUST 复用现有输入区的文本、附件上传、发送与停止；运行中 MUST 显示停止入口，停止只结束当前轮，不关闭会话。

#### Scenario: 停止当前轮

- **WHEN** 用户在运行中点击停止
- **THEN** 调用取消接口
- **AND** 会话窗口保留
