## ADDED Requirements

### Requirement: 结果列用符号表达执行结果

任务清单 MUST 把原来的「执行状态」列改名为「结果」，并按执行结果给符号：成功 MUST 显示 ✅、失败 MUST 显示 ❌、执行中与暂停 MUST 显示动效 Loading 圆圈、待执行/已中断/任务取消 MUST 保留文字。列内 MUST NOT 把「取消」「中断」「暂停」显示成 ❌。

每个符号 MUST 带可读名（`aria-label` 与悬停提示使用该行的真实状态文案），MUST NOT 只靠颜色或图形传达语义。动效 MUST 遵守「减少动效」偏好：用户开启后圆圈不再旋转，但仍保留圆圈形状与可读名。

#### Scenario: 成功与失败一眼可辨

- **WHEN** 用户查看一行成功任务与一行失败任务
- **THEN** 结果列分别显示 ✅ 与 ❌
- **AND** 两者悬停提示分别为「任务成功」「任务失败」

#### Scenario: 执行中与暂停是动效而不是文字

- **WHEN** 用户查看一行执行中任务，或一行暂停任务
- **THEN** 结果列显示旋转中的 Loading 圆圈
- **AND** 悬停提示分别为「执行中」「任务暂停」

#### Scenario: 取消与中断不被误读成失败

- **WHEN** 用户查看一行取消任务与一行中断任务
- **THEN** 结果列分别显示文字「任务取消」「已中断」
- **AND** 两行都不出现 ❌

## MODIFIED Requirements

### Requirement: 任务行只保留执行与归属列

任务清单表格 MUST 只渲染这些列：编号、工作流、编排、用例、结果、设备、创建人、创建、耗时、平台费用、操作。种类与附件两列 MUST NOT 出现在表头与行内。接口 MUST 继续返回 `orchestration`、`kind`、`device`、`attachment_filename` 等既有字段，MUST NOT 因删列收缩响应。设备列对没有设备的任务（目标、团队编排）MUST 显示「—」。

编排列 MUST 以标签呈现，文案 MUST 为「SOP」「目标」「团队」，悬停 MUST 给出官方编排键 `sop` / `goal` / `team`；缺少编排值时 MUST 显示「—」，MUST NOT 编造。

#### Scenario: 表头不含被删的三列

- **WHEN** 用户打开任务清单
- **THEN** 表头依次为编号、工作流、编排、用例、结果、设备、创建人、创建、耗时、平台费用、操作
- **AND** 不出现种类与附件（编排已恢复为标签列）

#### Scenario: 编排是标签而不是长文本

- **WHEN** 用户查看一行 `sop` 编排的任务
- **THEN** 编排列是一个写着「SOP」的标签
- **AND** 悬停提示为 `sop`

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/tasks/`
- **THEN** 每行仍带 `orchestration`、`kind`、`attachment_filename` 等字段
