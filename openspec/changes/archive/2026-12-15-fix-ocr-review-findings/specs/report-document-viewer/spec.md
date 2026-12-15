## ADDED Requirements

### Requirement: 运行中的步骤显示执行中

报告文档的 `checks[].state` 或 `phases[].state` 为 `running` 时，查看器 MUST 显示「执行中」，MUST NOT 将其渲染为「未通过」，也 MUST NOT 把它当作 `unrun` 的「未执行」样式。

#### Scenario: 运行中步骤显示执行中

- **WHEN** 报告文档的验收事项或子目标状态为 `running`
- **THEN** 该条结论显示「执行中」
- **AND** 不出现「未通过」「未执行」文案，也不套用失败或未执行的语义色

### Requirement: 孤儿运行目录清扫失败可观测

`POST /api/reports/clear/` 清扫没有台账记录的孤儿运行目录时，删除失败 MUST 计入响应 `failed`。同一目录若已在台账驱动流程中处理，MUST NOT 重复计数；台账驱动的 `deleted` 语义仍为解绑的报告份数。

#### Scenario: 孤儿目录删除失败计入 failed

- **WHEN** 报告根目录下存在一个无台账记录、命名符合运行目录规则的目录，且该目录因文件占用无法删除
- **THEN** 响应 `failed` 大于 0
- **AND** 非运行目录保持存在，台账条目的解绑不受影响
