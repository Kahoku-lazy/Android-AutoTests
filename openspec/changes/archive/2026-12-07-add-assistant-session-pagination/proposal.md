## Why

搜索解决“找得到”，但会话几百条时左栏仍一次拉全量；需要分页，首屏 50 条，底部按需追加。

## What Changes

- sessions 接口在传 `limit` 时返回 `{sessions, has_more}`，支持 `offset`；不传 `limit` 保持数组兼容。
- 会话台首屏 50 条，底部「加载更多会话」按 offset 追加。
- 搜索、5 秒轮询与分页共存：搜索重置到第一页，轮询保留已加载数量。
- 后端用 `limit+1` 判断 `has_more`。

## Capabilities

### Modified Capabilities

- `ai-assistant-session-workbench`: 会话列表分页。
