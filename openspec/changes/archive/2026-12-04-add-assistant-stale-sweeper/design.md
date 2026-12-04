## Decisions

- 守护线程放 `backend/apps/ai_assistant/sweeper.py`，由 `AppConfig.ready` 启动；模块级 `_started` 防重复。
- 30 秒间隔；每次 `close_old_connections()` 后调用 `api.sweep_stale_threads()`，`finally` 再关连接。
- 异常分两类：库不可用静默重试，其它写日志。
- 多进程无需选主：`sweep_stale_running` 用条件更新，重复执行无副作用。
- 测试环境沿用现有 `TESTING`/`pytest` 判断，直接跳过启动。
