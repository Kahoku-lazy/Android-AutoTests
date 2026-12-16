## ADDED Requirements

### Requirement: 点阵候选点紧凑返回

`adb_screenshot_grid` 的返回元信息 MUST 用按行优先排列的四元组数组 `marks` 表示候选点，每项依次为 `[行号, 列号, nx, ny]`；MUST 保留 `grid` 元数据、`screen`、`fresh`/`settled`/`frame_age_ms`、耗时、时间戳与图片块。图片上的点阵标注、点的数量、顺序与坐标 MUST NOT 变化；工具名与入参 MUST NOT 变化。

#### Scenario: 3×3 点阵返回九个四元组

- **WHEN** 模型调用 `adb_screenshot_grid` 且 `size=3`
- **THEN** 元信息 `marks` 为长度 9 的数组，每项是 `[row, col, nx, ny]`
- **AND** 第 1 项行号与列号均为 1，第 9 项行号与列号均为 3

#### Scenario: 点阵图片与坐标保持一致

- **WHEN** 模型按某个四元组的 `nx`、`ny` 点击
- **THEN** 点击位置对应点阵图上该行该列圆环的中心
