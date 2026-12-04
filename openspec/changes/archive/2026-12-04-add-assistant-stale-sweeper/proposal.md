## Why

`running` 失联目前只在读取会话详情时判定；如果用户不再打开该会话，状态会一直停在运行中。需要在服务进程内周期清扫，补运行态兜底。

## What Changes

- 应用启动时保留一次启动清扫。
- 新增守护线程，每 30 秒调用 `sweep_stale_threads()`；多进程各自清扫，条件更新幂等。
- 测试/`pytest` 环境不启动线程，避免测试库被后台任务干扰。
- 清扫异常只记日志，不阻断进程。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 失联运行态周期清扫。
