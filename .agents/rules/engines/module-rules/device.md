# device

改这个包时会碰到别的包，代码里看不出的边界：

- 对外只有 `action.py`。`backend` 与 `ae_harness` 不 import `engines.device.android`。Harness 侧经 `ae_harness/tools/adb/` 暴露给调用方。
- 不反向依赖 `backend_bridge` 或 `ae_harness`。过程日志走 `utils.logs`。
- 不写设备池、锁或任务表。这些台账在 `backend`。
- 动作名以 `action` 为准。Android 实现不另起别名。
- 含非 ASCII 的文本输入走 `utils/adb_keyboard.py`。安装、广播或切换失败直接抛错，不退回 `input text`，避免静默截掉非 ASCII。
