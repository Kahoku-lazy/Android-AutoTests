## 1. 后端

- [x] 1.1 `message_page(thread, before, limit)` 返回消息、`has_more`、`next_before`；消息行补 `id`。
- [x] 1.2 详情接口解析 `limit`/`before`；不传 `limit` 保持全量。
- [x] 1.3 灰盒用例覆盖首屏、上翻、全量兼容。

## 2. 前端

- [x] 2.1 `pollThread` 支持 `before`/`limit` 并返回分页字段。
- [x] 2.2 会话台首屏 50 条、顶部加载更早、按 `id` 合并轮询结果。
- [x] 2.3 用例覆盖首屏与上翻。

## 3. 门禁

- [x] 3.1 后端测试 / ruff / format 通过。
- [x] 3.2 前端 typecheck / lint:styles / vitest / build 通过。
- [x] 3.3 `openspec validate` 通过。
