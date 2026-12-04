## MODIFIED Requirements

### Requirement: 聊天模式是会话台而非助手网格

`/ai-assistant` 聊天模式 MUST 展示左侧会话窗口栏与右侧聊天区，MUST NOT 再以助手卡网格作为主内容。左栏 MUST 支持新建、切换、删除会话与收起/展开；删除入口 MUST 位于聊天区右上角且使用图标，MUST 调用删除接口并明确不可恢复。运行报告入口 MUST 位于「新建对话」上方，MUST NOT 放在聊天区顶部。

#### Scenario: 新建会话

- **WHEN** 用户点击「新建对话」
- **THEN** 创建一个空会话并选中
- **AND** 左侧列表出现该窗口

#### Scenario: 关闭会话

- **WHEN** 用户点击右上角删除图标并确认
- **THEN** 会话与消息记录被删除
- **AND** 若有其它会话则切到第一个

#### Scenario: 收起会话栏

- **WHEN** 用户点击会话栏的收起按钮
- **THEN** 左栏隐藏、聊天区占满
- **AND** 可以再次展开

### Requirement: 同一会话可切换助手且历史连续

助手/模型切换器 MUST 位于输入区右侧，MUST NOT 放在聊天区顶部。用户选择助手后，下一条发送 MUST 带该助手 `assistant_id`。选中项 MUST 有淡青色填充。切换 MUST NOT 清空已显示的消息。运行中 MUST 禁止切换助手。

#### Scenario: 切换后继续发

- **WHEN** 会话里已有 A 的回复，用户切到 B 并发送
- **THEN** 请求带 B 的 `assistant_id`
- **AND** 消息流里 A 的历史仍保留
- **AND** 新回复标记为 B

#### Scenario: 运行中禁止切换

- **WHEN** 当前会话状态为 running
- **THEN** 助手切换器不可用
- **AND** 发送按钮不可用

## ADDED Requirements

### Requirement: 会话名称可自定义

会话标题 MUST 支持双击进入编辑并用重命名接口保存；MUST NOT 只在本地改名。空标题 MUST 回落为默认「对话 N」。对话页 MUST NOT 在消息头展示当前模型名。

#### Scenario: 重命名会话

- **WHEN** 用户双击标题、输入新名称并回车
- **THEN** 调用重命名接口
- **AND** 左栏与标题显示新名称

#### Scenario: 不显示模型名

- **WHEN** 会话有助手回复
- **THEN** 消息头只显示助手名与时间
- **AND** 不显示模型名
