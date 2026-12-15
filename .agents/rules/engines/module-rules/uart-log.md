# uart-log

改这个包时会碰到别的包，代码里看不出的边界：

- 本包做采集、落盘与已落盘日志文件的只读检索（`query.py`，时间区间 + 正则，不写文件）。`sl_` 表、开关台账与 API 在 `backend/apps/serial_log`，不在这里写。
- 不反向依赖 `backend_bridge` 或 `ae_harness`。过程日志走 `utils.logs.serial_log`。
- `MAX_PORTS` 是同时打开的上限。超限必须能从日志看出，不得假装开关成功。同一端口重复打开不得再起一份监听。
- 改行协议或落盘路径前，先核对 `serial_log` 的读取方。采集契约不在本包单独成立。
