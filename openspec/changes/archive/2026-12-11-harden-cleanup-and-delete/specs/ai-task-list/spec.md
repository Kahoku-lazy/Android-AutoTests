## ADDED Requirements

### Requirement: 批量删除任务的可见范围与数量约束

`POST /api/tasks/delete/` MUST 只删除当前用户可见的任务（`task_kind` 为 SOP 且 `created_by` 等于当前用户），MUST NOT 按 id 删除他人任务。

`ids` MUST 为非空的正整数数组：元素不是正整数时 MUST 拒绝该请求（400），MUST NOT 通过类型转换接受布尔值或小数；重复 id MUST 去重；单次条数 MUST 不超过 200，超限 MUST 返回 400。

单条删除抛错 MUST 只让该条计入 `failed`，MUST NOT 中断整批，MUST NOT 让已删除的行回滚成未知状态。

#### Scenario: 他人任务不可批量删除

- **WHEN** 用户提交的 `ids` 里包含另一位用户创建的任务
- **THEN** 该条计入 `failed`，任务仍然存在
- **AND** 本人的任务照常删除

#### Scenario: 非法 id 直接拒绝

- **WHEN** `ids` 含 `true`、`2.9`、`"abc"` 或空数组
- **THEN** 接口返回 400
- **AND** 不删除任何任务

#### Scenario: 超过上限被拒绝

- **WHEN** 一次提交超过 200 个 id
- **THEN** 接口返回 400，一条都不删

#### Scenario: 单条失败不中断整批

- **WHEN** 批量删除中途某条删除抛错
- **THEN** 该条计入 `failed`，其余条目继续删除
- **AND** 响应仍为成功信封，`deleted` 与 `failed` 之和等于去重后的提交条数
