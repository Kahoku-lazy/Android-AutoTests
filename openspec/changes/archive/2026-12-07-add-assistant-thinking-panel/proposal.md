## Why

思考流只显示在运行中的草稿消息里，结果落库后草稿被替换，思考内容就消失了。用户需要在结果完成后仍能回看思考，且默认折叠不占空间。

## What Changes

- 消息行返回该轮 `thinking`：从报告目录的 `stream.jsonl` 聚合 thinking 行，不新增表字段。
- 会话台对带 thinking 的助手消息渲染折叠面板，默认收起。
- 运行中仍显示实时思考；完成后由最终消息的折叠面板接替。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 思考过程持久显示与折叠。
