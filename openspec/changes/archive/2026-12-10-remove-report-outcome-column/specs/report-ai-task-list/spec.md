## ADDED Requirements

### Requirement: 报告台账列集合不含结果摘要

报告台账 MUST 只展示「来源、用例 / 助手、关联、生成时间、操作」五列，MUST NOT 再展示「结果摘要」列。行内 MUST NOT 再渲染 SOP 通过/失败标识、设备与耗时，也 MUST NOT 再渲染智能体摘要文案。接口响应 MUST 保持不变：删列 MUST NOT 收缩 `GET /api/reports/` 的 `items` 字段。

#### Scenario: 台账不出现结果摘要列

- **WHEN** 登录用户打开 `/reports`
- **THEN** 表头只有来源、用例 / 助手、关联、生成时间、操作
- **AND** 行内不出现通过/失败标识、设备与耗时、摘要文案

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/reports/`
- **THEN** `items` 仍返回原有字段（含 `summary`、`device`、`duration`、`status`）
