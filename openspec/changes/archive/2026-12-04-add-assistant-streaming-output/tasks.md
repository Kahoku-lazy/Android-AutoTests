## 1. 后端

- [x] 1.1 `TurnStream` 按 `seq` 写 `start/delta/thinking/tool/done`；写失败不阻断。
- [x] 1.2 流读取接口 `?after=`，复用会话归属；旧轮 done 在 running 时返回空。
- [x] 1.3 用例覆盖流文件读取与写入。

## 2. 前端

- [x] 2.1 `streamThread` 客户端。
- [x] 2.2 运行中 400ms 拉增量，显示草稿消息与思考；`done` 后停止并刷新。
- [x] 2.3 用例覆盖增量草稿。

## 3. 门禁

- [x] 3.1 后端测试 / ruff / format 通过。
- [x] 3.2 前端 typecheck / lint:styles / vitest / build 通过。
- [x] 3.3 `openspec validate` 通过。
