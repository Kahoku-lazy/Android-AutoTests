# ai-assistant-session-workbench Specification

## Purpose

把平台助手的聊天模式做成真正的会话台：左栏管理会话窗口，右侧连续对话，可在同一会话里切换助手并查看按助手分组的运行报告。

## Requirements

### Requirement: 聊天模式是会话台而非助手网格

`/ai-assistant` 聊天模式 MUST 展示左侧会话窗口栏与右侧聊天区，MUST NOT 再以助手卡网格作为主内容。左栏 MUST 支持新建、切换、删除会话与收起/展开；删除入口 MUST 位于每个会话卡片右上角且使用图标，MUST 调用删除接口并明确不可恢复。聊天区头部 MUST NOT 放删除按钮。运行报告入口 MUST 位于「新建对话」上方，MUST NOT 放在聊天区顶部。会话栏 MUST NOT 显示「离开页面不中断」提示。

#### Scenario: 新建会话

- **WHEN** 用户点击「新建对话」
- **THEN** 创建一个空会话并选中
- **AND** 左侧列表出现该窗口

#### Scenario: 关闭会话

- **WHEN** 用户点击会话卡片右上角删除图标并确认
- **THEN** 会话与消息记录被删除
- **AND** 若有其它会话则切到第一个

#### Scenario: 收起会话栏

- **WHEN** 用户点击会话栏的收起按钮
- **THEN** 左栏隐藏、聊天区占满
- **AND** 可以再次展开

### Requirement: 同一会话可切换助手且历史连续

助手/模型切换器 MUST 位于发送按钮右侧，与上传、输入框、发送按钮同一行，MUST NOT 放在聊天区顶部。用户选择助手后，下一条发送 MUST 带该助手 `assistant_id`。选中项 MUST 有淡青色填充。切换 MUST NOT 清空已显示的消息。运行中 MUST 禁止切换助手。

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
