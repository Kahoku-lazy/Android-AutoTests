## ADDED Requirements

### Requirement: UI 动作后固定等待稳定时间

`adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key`、`adb_input_text` 在动作成功执行后 MUST 等待 1.5 秒再返回结果；带 `with_screen=true` 时 MUST 先截取动作后画面，再等待 1.5 秒后返回，以免错过短暂弹窗。只读工具和 `adb_app_start` 的既有就绪等待 MUST NOT 叠加该延时。等待 MUST 只发生在动作成功路径，失败结果仍立即返回；返回的 `timestamp` 与 `cost_ms` 语义保持不变。

#### Scenario: 点击后等待再返回

- **WHEN** 模型调用 `adb_tap` 且设备执行成功
- **THEN** 工具在动作后至少等待 1.5 秒才返回结果

#### Scenario: 等待后再取动作后截图

- **WHEN** 模型调用 `adb_swipe(..., with_screen=true)`
- **THEN** 工具先执行滑动并截取动作后画面，再等待 1.5 秒后返回

#### Scenario: 只读工具不增加延时

- **WHEN** 模型调用 `adb_screenshot` 或 `adb_dump_ui`
- **THEN** 工具不附加 1.5 秒等待
