## ADDED Requirements

### Requirement: 设备工具结果带本次耗时并省略冗余

每个 adb 设备工具返回结果 MUST 保留 `timestamp` 并附带本次调用的 `cost_ms`。结果 MUST NOT 再携带 `serial`、`bytes`、`original_bytes`、`media_type`、`image` 这些决策不需要的元数据；图片块本身、`screen` 原始分辨率、`marks` 候选点、`fresh`/`settled`/`frame_age_ms` 等影响判断的字段与错误信息 MUST 保留。工具名、入参与图片块位置 MUST 保持不变，包装失败 MUST NOT 改变动作是否已经执行的结果。

#### Scenario: 动作结果带耗时

- **WHEN** 模型调用任一 adb 设备工具
- **THEN** 返回结果同时含 `timestamp` 与本次调用耗时 `cost_ms`

#### Scenario: 截图结果保留关键字段

- **WHEN** 调用 `adb_screenshot` 或 `adb_screenshot_grid`
- **THEN** 结果仍含图片块、`screen`、`marks`（网格时）与新鲜度字段
- **AND** 结果不再含 `serial`、`bytes`、`original_bytes`、`media_type`、`image`

### Requirement: 重复坐标操作给出提示

同一任务/会话内，以相同工具和相同归一化坐标重复执行动作时，工具结果 MUST 附带重复次数 `repeat_count`、包含该坐标与次数的 `warning`，以及近期重复动作的 `repeated_actions` 列表（每项含工具、坐标与次数）。记录 MUST 在锁定设备的任务/会话开始时重置，MUST NOT 把上一条任务的重复记录带到下一条任务。提示 MUST NOT 影响设备动作的执行。

#### Scenario: 同一坐标第二次点击

- **WHEN** 同一任务内对同一归一化坐标连续调用 `adb_tap` 两次
- **THEN** 第二次结果含 `repeat_count=2`、指向该坐标的警告与重复动作列表

#### Scenario: 新任务重置记录

- **WHEN** 新任务锁定设备开始运行
- **THEN** 上一条任务的重复坐标记录不再出现

### Requirement: 动作工具可选同时返回动作后截图

`adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key` MUST 支持可选布尔参数 `with_screen`（默认 false）。为 true 且动作成功时，结果 MUST 在原有动作元信息之外附带动作后的截图图片块；动作 MUST 只执行一次，截图 MUST 读取动作后的可见页面。为 false 时返回结构与既有 JSON 文本保持一致。

#### Scenario: 点击并直接拿新画面

- **WHEN** 模型调用 `adb_tap(nx, ny, with_screen=true)`
- **THEN** 设备只发生一次点击
- **AND** 结果同时含点击元信息与点击后的截图

#### Scenario: 默认行为不变

- **WHEN** 模型调用上述动作且不传 `with_screen`
- **THEN** 返回与变更前一致的 JSON 文本结构
