## Why

长会话一次返回全部消息，前端渲染与轮询都会随消息量变慢；需要按游标分页，首屏只取最近消息，上翻再补更早的。

## What Changes

- 详情接口支持 `limit` 与 `before`：返回最新一页、`has_more`、`next_before`。
- 不传 `limit` 时保持全量返回，兼容旧对话页。
- 会话台首屏取最近 50 条，顶部「加载更早消息」按游标补页，轮询只合并新消息。
- 消息行新增 `id`，用于去重与游标。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 长会话消息分页。

## Impact

后端 `assistant_threads` / 详情 View；前端 `pollThread`、`SessionWorkbench`；不改表结构。
