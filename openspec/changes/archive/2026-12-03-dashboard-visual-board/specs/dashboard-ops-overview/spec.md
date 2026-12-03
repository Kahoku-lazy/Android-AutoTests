## REMOVED Requirements

### Requirement: Ordinary users do not receive operator counts

**Reason**: 统计响应不再返回 `ops`（运营计数整块移除）。模型配置数已改由顶层 `models.total` 下发给所有登录身份，"普通用户不获得运营计数"这条约束失去作用对象。

**Migration**: 见 `dashboard-stats-contract` 的「统计响应顶层字段」：顶层 11 个字段对全部身份一致，不存在 `ops`。

### Requirement: Operator overview counts two configuration sets

**Reason**: `ops` 对象与其计数字段已删除，账号总数不再由仪表盘提供。

**Migration**: 模型配置数由顶层 `models.total` 承接；账号总数请到运营控制台 `/ops/users` 查看，不再进仪表盘统计接口。

### Requirement: Operator overview renders two entry cards

**Reason**: 仪表盘不再有「运营配置」子区，用户管理与模型配置两张入口卡已移除。

**Migration**: 模型配置改为所有人可见的第五张指标卡（见 `dashboard-visual-board` 的「指标卡组固定五张且顺序固定」）；`/ops/users` 仍由侧栏「运营 → 用户管理」进入。
