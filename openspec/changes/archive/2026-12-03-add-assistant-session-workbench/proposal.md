## Why

UI-1 的聊天模式只是助手选择页，与原型会话台差距大。会话模型已具备跨助手会话、每轮 `assistant_id` 与历史回放，前端现在可以把 `/ai-assistant` 聊天模式做成真正的「左窗口 + 右消息流 + 切助手 + 报告抽屉」。

## What Changes

- 聊天模式改为会话台：左栏列出当前用户会话（新建/切换/关闭），右侧为消息流、助手切换器、报告抽屉与输入区。
- 接 `GET/POST /api/ai/assistants/sessions/`；发送带 `assistant_id`；关闭走 `close/`。
- 消息按 `assistant_id` 显示头像/名称；报告按助手分组。
- 配置模式保持不变。
- 运行中禁用切换助手与发送，提供停止；窗口切换不丢本轮。

## 关联文档

无 PRD 编号：由会话台原型与 UI-2 批次触发。

## Capabilities

### New Capabilities

- `ai-assistant-session-workbench`: 会话台窗口栏、消息流、助手切换、报告抽屉与输入区。

### Modified Capabilities

无。

## Impact

- 前端：`modules/ai-assistant/` 新增 `SessionWorkbench.vue` 与样式，`index.vue` 聊天模式接入；`api/assistants.ts` 增加 sessions/close/send 助手参数。
- 复用：`ChatComposer`、`AssistantCard` 数据、`message_rows`、日志接口。
- 不改后端；不新增依赖。
