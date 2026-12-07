## Why

取消令牌、报告 ticket 都放在进程内存：多 worker 部署时，取消请求落到 A、运行在 B，B 收不到；日志 ticket 也只有签发实例能验。需要把取消与 ticket 变成跨实例可用的状态。

## What Changes

- 线程新增 `cancel_requested_at`；取消先原子写库，再取消本实例令牌。
- 心跳线程每 5 秒读线程状态：发现取消标记就取消本实例的运行令牌，跨实例在下一拍生效。
- 已取消的轮次即使模型随后完成，`finish_message` 也保持 `cancelled`，不被 `done` 覆盖。
- 日志 ticket 改为短时签名 token（60 秒），不再依赖进程内字典。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 多实例取消与 ticket。
