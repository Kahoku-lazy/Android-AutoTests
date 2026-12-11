## ADDED Requirements

### Requirement: 报告删除的归属由服务端判定

`POST /api/reports/delete/` MUST 只按 locator（SOP 为 `run` + `name`，智能体为 `thread_id` + `report_id`）在服务端反查归属，MUST NOT 信任客户端提供的任务 id、助手 id 或任何"归属"字段。反查命中 0 条时该条 MUST 计为失败并跳过删除。

命中的归属任务 MUST 全部处于终态；存在排队中或运行中的任务时，该条 MUST 拒绝删除并计为失败，MUST NOT 删掉正在写入的运行目录。

产物删除成功后 MUST 解除全部命中归属上的报告定位；实际解绑条数为 0 时该条 MUST 计为失败。MUST NOT 出现「产物已删、台账仍有行」的幽灵行。

#### Scenario: 客户端多传归属 id 不生效

- **WHEN** 删除请求里带有与 locator 不匹配的 `task_id`
- **THEN** 服务端按 `run` + `name` 反查归属并删除该报告的产物
- **AND** 台账中该行消失、`document` 接口返回 404

#### Scenario: 不存在的定位被拒绝

- **WHEN** 请求删除一个没有任何任务或消息引用的 `run` + `name`
- **THEN** 该条计为失败，产物与台账都不变

#### Scenario: 运行中的报告不可删除

- **WHEN** locator 命中的任务仍处于排队中或运行中
- **THEN** 该条计为失败
- **AND** 运行目录与其中的记录文件保持完整

### Requirement: 报告清空可重试且只清运行目录

`POST /api/reports/clear/` 在产物删除存在失败项时 MUST 只解绑本次真正删掉产物的报告归属，MUST NOT 解绑失败项的归属，以便用户重试。

清空 MUST 只删除符合运行目录命名（`YYYYMMDD_HHMMSS` 或带 `_N` 后缀）的目录；不符合命名的目录 MUST 跳过并记录日志，MUST NOT 被递归删除。

#### Scenario: 部分清空失败不丢台账

- **WHEN** 某个运行目录因文件占用删除失败
- **THEN** 响应 `failed` 大于 0
- **AND** 该运行对应任务的报告定位仍然保留，台账仍能查到该行

#### Scenario: 非运行目录不会被清空

- **WHEN** 报告根目录下存在一个不匹配运行目录命名的子目录
- **THEN** 清空后该目录仍然存在
- **AND** 只有运行目录被删除
