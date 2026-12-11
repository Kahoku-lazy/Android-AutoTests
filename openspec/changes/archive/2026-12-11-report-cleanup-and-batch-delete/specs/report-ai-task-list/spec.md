## ADDED Requirements

### Requirement: 报告台账支持勾选批量删除与清空

报告台账 MUST 提供行勾选（首列复选框，支持全选当前页），并 MUST 提供 `删除所选（N）` 与 `调试 · 清空` 两个动作。`删除所选` 在未勾选时 MUST 禁用；`调试 · 清空` 在台账为空时 MUST 禁用。两个动作 MUST 先弹二次确认，确认文案 MUST 说明删除不可恢复且包含截图与事件记录。

确认后前端 MUST 用一次请求提交全部所选行（SOP 行带 `run` 与 `name`，智能体行带 `thread_id` 与 `report_id`）。成功返回后 MUST 清空勾选、重新拉取台账，并 MUST 让页码回到有效范围。响应里 `failed` 大于 0 时 MUST 提示成功与失败条数。

删除失败 MUST 只提示错误，MUST NOT 清空勾选，便于重试。

#### Scenario: 勾选两行删除

- **WHEN** 用户勾选两行报告并点「删除所选（2）」后确认
- **THEN** 两行从台账消失，概览的报告总数减 2
- **AND** 勾选状态清空

#### Scenario: 未勾选时禁用

- **WHEN** 台账有行但未勾选任何行
- **THEN** `删除所选（0）` 处于禁用态

#### Scenario: 清空台账

- **WHEN** 用户点「调试 · 清空」并确认
- **THEN** 台账显示空态，概览计数归零
- **AND** 页面停在有效的第一页

#### Scenario: 取消确认不删除

- **WHEN** 用户在二次确认弹窗里点取消
- **THEN** 不发起删除请求
- **AND** 勾选与列表保持原样

## MODIFIED Requirements

### Requirement: 报告台账列集合不含结果摘要

报告台账 MUST 展示「来源、AI助手、用例、关联、生成时间、操作」六列，MUST NOT 展示「结果摘要」列。台账首列 MUST 是行勾选框，用于批量删除；该勾选列 MUST NOT 计入上述六列数据列。

`AI助手` 列 MUST 显示该报告的责任方：SOP 行为工作流名称，智能体行为助手名称（名称为空时回退助手编号）。`用例` 列 MUST 显示用例名称；没有用例名称时 MUST 显示该行的任务编号（SOP 行取任务 ID，智能体行取助手编号）。

除操作列固定宽度外，其余列 MUST 按可用宽度分摊，MUST NOT 出现单列独占剩余宽度造成的大片留白。行内 MUST NOT 再渲染 SOP 通过/失败标识、设备与耗时，也 MUST NOT 再渲染智能体摘要文案。接口响应 MUST 保持不变：删列 MUST NOT 收缩 `GET /api/reports/` 的 `items` 字段。

#### Scenario: 台账不出现结果摘要列

- **WHEN** 登录用户打开 `/reports`
- **THEN** 表头依次为勾选、来源、AI助手、用例、关联、生成时间、操作
- **AND** 不出现结果摘要列

#### Scenario: SOP 行与智能体行的两列取值

- **WHEN** 列表同时存在 SOP 报告与智能体报告
- **THEN** SOP 行的 `AI助手` 为工作流名称、`用例` 为用例名称；用例名称为空时 `用例` 显示任务 ID
- **AND** 智能体行的 `AI助手` 为助手名称、`用例` 为助手编号

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/reports/`
- **THEN** `items` 仍返回原有字段（含 `summary`、`device`、`duration`、`status`）
