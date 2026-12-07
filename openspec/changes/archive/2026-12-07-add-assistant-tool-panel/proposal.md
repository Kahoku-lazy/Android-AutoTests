## Why

后端流里已经发 `tool` 事件，但前端只显示文本和思考，用户看不到模型正在查设备、读文件还是等工具返回；结果完成后工具状态也会消失。

## What Changes

- 消息行返回该轮工具事件：从 `stream.jsonl` 聚合 `start` 与结果，同名 start 被结果收口。
- 会话台对带工具的助手消息渲染默认收起的「工具调用」面板；运行中实时更新工具状态。
- 工具状态显示为：调用中 / 已完成 / 失败 / 已返回。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 工具事件展示与折叠。
