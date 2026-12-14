## MODIFIED Requirements

### Requirement: SOP report rows carry case identity and task id

`source` 为 `sop` 的行 MUST 携带：`report_run`、`report_name`（查看定位）、`task_id`（关联任务 ID）、`task_title`、`case_label`（用例名称）、设备展示名、任务终态、`verdict`（结论，取值为 `pass` / `fail`）、起止时间与耗时文案。`case_label` MUST 只由任务冻结的用例身份算出，口径与任务清单、BUG 单一致：一条用例显示标题；多条显示「第一条标题 · 共 N 条」；里程碑来源显示「里程碑」；没有用例身份显示空串。系统 MUST NOT 回读用例库，也 MUST NOT 从步骤名或附件正文反推用例名。

`verdict` MUST 由该任务的结果派生，MUST NOT 通过读取磁盘上的报告文档得到；任务终态为完成时 MUST 为 `pass`，为失败时 MUST 为 `fail`。`verdict` 与同一份报告文档的结论 MUST 一致。

#### Scenario: 单用例报告行

- **WHEN** 报告对应任务的冻结身份只含一条用例
- **THEN** 该行 `case_label` 为该用例标题，`task_id` 为任务编号

#### Scenario: 多用例与里程碑

- **WHEN** 冻结身份含多条用例，或来源为里程碑
- **THEN** `case_label` 分别为「第一条标题 · 共 N 条」或「里程碑」

#### Scenario: 无用例身份

- **WHEN** 任务没有冻结用例身份（旧任务或里程碑外无行）
- **THEN** `case_label` 为空串，页面显示「—」，不编造用例名

#### Scenario: 行结论与任务终态一致

- **WHEN** 一条 SOP 任务因验收驳回进入失败终态
- **THEN** 该行 `verdict` 为 `fail`
- **AND** 它对应的报告文档结论也是 FAIL

### Requirement: 报告台账列集合不含结果摘要

报告台账 MUST 展示「来源、结论、AI助手、用例、关联、生成时间、操作」七列，MUST NOT 展示「结果摘要」列。台账首列 MUST 是行勾选框，用于批量删除；该勾选列 MUST NOT 计入上述七列数据列。

`结论` 列 MUST 是该行唯一的通过/失败呈现位置：SOP 行显示 `PASS` / `FAIL` 短标记并按结论取语义色，智能体行 MUST 显示「—」；行内其它列 MUST NOT 再渲染通过/失败标识、设备与耗时，也 MUST NOT 再渲染智能体摘要文案。`结果摘要`（长文案）MUST NOT 恢复。

`AI助手` 列 MUST 显示该报告的责任方：SOP 行为工作流名称，智能体行为助手名称（名称为空时回退助手编号）。`用例` 列 MUST 显示用例名称；没有用例名称时 MUST 显示该行的任务编号（SOP 行取任务 ID，智能体行取助手编号）。

除操作列固定宽度外，其余列 MUST 按可用宽度分摊，MUST NOT 出现单列独占剩余宽度造成的大片留白。接口响应 MUST 保持不变：改列 MUST NOT 收缩 `GET /api/reports/` 的 `items` 字段，新增的 `verdict` 为增量字段。

#### Scenario: 台账不出现结果摘要列

- **WHEN** 登录用户打开 `/reports`
- **THEN** 表头依次为勾选、来源、结论、AI助手、用例、关联、生成时间、操作
- **AND** 不出现结果摘要列

#### Scenario: SOP 行与智能体行的两列取值

- **WHEN** 列表同时存在 SOP 报告与智能体报告
- **THEN** SOP 行的 `AI助手` 为工作流名称、`用例` 为用例名称；用例名称为空时 `用例` 显示任务 ID
- **AND** 智能体行的 `AI助手` 为助手名称、`用例` 为助手编号、`结论` 显示「—」

#### Scenario: 结论列按语义色区分

- **WHEN** 台账里同时有 PASS 与 FAIL 的 SOP 行
- **THEN** 两种标记使用不同的语义色
- **AND** 标记文字仍可读，不依赖颜色单独表达结论

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/reports/`
- **THEN** `items` 仍返回原有字段（含 `summary`、`device`、`duration`、`status`）
- **AND** 额外返回 `verdict`
