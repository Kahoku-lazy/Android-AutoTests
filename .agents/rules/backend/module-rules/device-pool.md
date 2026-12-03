# device-pool

改这个模块时会碰到别的模块，代码里看不出的边界：

- 物理连接在 `engines/device/`。本 App 只登记「谁占着哪台设备」；其他 App 要占用、扫描或断开时走本 App 的 `api.py`，不碰 `manager.py`。
- `current_serial` 是进程内指针，不落库，重启即空。每台设备的连接信息与状态以 `Device` 表为准。
- `GET /api/devices/current/` 不是纯读。它会连一次 ADB 取分辨率和前台应用，同一设备 10 秒内复用上次结果。
- `mode=observe` 会建 `lock_type="observe"` 的锁，TTL 1800 秒，由心跳兜底回收。`disconnect-observe` 只释放观察占用，不删设备记录。
- `observe` 与普通 `user` 锁是否互斥，以及两种断开对 `current_serial` 的差异，代码里没有统一说明。改这块前先确认语义，不凭接口名推断。
