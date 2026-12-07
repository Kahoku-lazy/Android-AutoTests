## 1. 后端

- [x] 1.1 流接口支持 `wait` 0–20 秒，有新行/结束/删除/超时返回。
- [x] 1.2 等待期间刷新线程状态并处理删除。

## 2. 前端

- [x] 2.1 `streamThread` 支持 `wait`。
- [x] 2.2 串行长轮询 + 退避 + 会话世代防旧循环。

## 3. 门禁

- [x] 3.1 后端测试 / ruff / format 通过。
- [x] 3.2 前端 typecheck / lint:styles / vitest / build 通过。
- [x] 3.3 `openspec validate` 通过。
