# serial-log

改这个模块时会碰到别的模块，代码里看不出的边界：

- 不 import `ai_assistant`，也不让 `ai_assistant` import 本 App。跨模块要读开关或关键词时走本 App 的 `api.py`。
- 采集、socket 与文件句柄在 `engines/uart_log`、`engines/device/logbus`、`engines/device/logfiles`、`utils/logs`。本 App 只做登记、启停和只读查询。
- `DEVICE_LOG_*` 同步只刷新 `origin=config` 的行，不得改写其开关，也不得创建、改写或删除 `origin=custom` 的行。
- 端口增删改按单端口增量生效。不用全局 reset；删除自定义端口只删登记，历史日志文件保留。
- 关键词真相源是 `sl_log_keywords`。不读已退役的 `device_log_keywords.json`，也不恢复 `/api/ai/log-keywords/` 或 `/api/ai/log-ports/`。
