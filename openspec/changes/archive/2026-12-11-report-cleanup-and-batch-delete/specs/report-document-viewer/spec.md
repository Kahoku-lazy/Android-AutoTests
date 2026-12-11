## ADDED Requirements

### Requirement: 报告产物可删除与清空

`POST /api/reports/delete/` MUST 接受 `items` 列表按行批量删除报告：SOP 行定位为 `run` + `name`，智能体行定位为 `thread_id` + `report_id`。`POST /api/reports/clear/` MUST 删除全部报告产物。两个接口 MUST 返回标准信封 `{status, data}`，`data` MUST 含成功条数 `deleted` 与失败条数 `failed`。

每条删除 MUST 依次执行两件事：先删除该次运行的产物（报告文档、媒体目录、事件记录、对齐记录与旧版 HTML），再解除归属任务 `result` 里的报告定位或助手消息的 `report_id`。定位 MUST 只允许落在报告根目录之内；任一定位段含路径分隔符、`..` 或指向非文件路径时 MUST 拒绝，且该条 MUST NOT 删除任何文件。

删除成功后：报告台账 MUST 不再出现该行；任务卡与 BUG 单上的报告入口 MUST 消失；该报告的 `document` 与 `media` 接口 MUST 返回 404。删除 MUST NOT 改变任务的其它字段、状态与媒体。

#### Scenario: 删除一份 SOP 报告

- **WHEN** 用户删除一份 SOP 报告
- **THEN** 该次运行的报告文档、媒体目录与事件记录从磁盘消失
- **AND** 任务仍在任务清单里，但不再带报告定位
- **AND** 报告台账不再出现该行，`document` 接口返回 404

#### Scenario: 删除智能体报告

- **WHEN** 用户删除一份智能体报告
- **THEN** 该次运行的产物目录被删除
- **AND** 对应助手消息的 `report_id` 被清空，消息本身保留

#### Scenario: 清空全部报告

- **WHEN** 用户确认「调试 · 清空」
- **THEN** 台账返回 0 行、概览计数归零
- **AND** 任务清单里的任务仍在，只是都不再带报告定位

#### Scenario: 非法定位被拒绝

- **WHEN** 删除请求里的 `run` 为 `../logs` 或 `name` 含路径分隔符
- **THEN** 该条计入失败，响应为 400 或成功但 `failed` 加一
- **AND** 报告根目录之外不删除任何文件

#### Scenario: 重复删除幂等

- **WHEN** 用户对同一份报告再次发起删除
- **THEN** 不抛错，产物不存在时按成功处理
- **AND** 台账仍不出现该行
