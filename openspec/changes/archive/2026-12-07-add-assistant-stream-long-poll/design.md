## Decisions

- 服务端每 200ms 读一次 `stream.jsonl`，无新行则 sleep，最多 `wait` 秒；单请求占用一个 worker，适合当前单机场景。
- 线程状态每轮刷新；删除时抛 `DoesNotExist` 直接结束等待。
- 前端用单个 `pumpStream` 串行循环，`streamGeneration` 防切会话后旧循环继续；失败 500ms、空返回 200ms 退避。
- 不用 NDJSON：长轮询无需处理代理缓冲与 fetch 流解析，先拿延迟收益。
