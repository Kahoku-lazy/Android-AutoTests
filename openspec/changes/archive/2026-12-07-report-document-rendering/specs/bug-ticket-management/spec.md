## MODIFIED Requirements

### Requirement: 有报告才提供查看入口

BUG 单详情在来源任务仍有报告定位时 MUST 提供「查看报告」，并 MUST 打开该任务本次运行的报告：定位到报告文档时 MUST 在 `/reports` 内以 `run`、`name` 查询参数打开报告视图；定位到旧版 HTML 归档时 MUST 以只读方式打开归档。没有报告定位，或来源任务已删除时，MUST 只显示任务编号，MUST NOT 链到 `/tasks/:id`，也 MUST NOT 显示不可用的报告按钮。报告入口 MUST NOT 把报告正文复制进 BUG 单，MUST NOT 回读报告正文来补全失败步骤。

#### Scenario: 有报告时可以打开

- **WHEN** 打开一张来源任务仍有报告定位的 BUG 单并点击「查看报告」
- **THEN** 打开该任务的报告（新报告进平台查看页，旧报告以归档打开）
- **AND** 页面不导航到 `/tasks/:id`

#### Scenario: 没有报告时不给死链

- **WHEN** 打开一张没有报告定位的 BUG 单
- **THEN** 仍能看到来源任务编号
- **AND** 不出现「查看报告」
- **AND** 不存在指向 `/tasks/:id` 的链接
