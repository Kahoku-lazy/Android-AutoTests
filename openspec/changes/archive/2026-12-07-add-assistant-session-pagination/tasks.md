## 1. 后端

- [x] 1.1 `list_sessions` 支持 limit/offset。
- [x] 1.2 sessions 接口返回 `{sessions, has_more}`，无 limit 保持数组。

## 2. 前端

- [x] 2.1 `listSessionPage` 客户端。
- [x] 2.2 首屏 50、加载更多、搜索重置、轮询保留。
- [x] 2.3 用例覆盖首屏与追加。

## 3. 门禁

- [x] 3.1 后端测试 / ruff / format 通过。
- [x] 3.2 前端 typecheck / lint:styles / vitest / build 通过。
- [x] 3.3 `openspec validate` 通过。
