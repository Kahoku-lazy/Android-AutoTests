## ADDED Requirements

### Requirement: 任务列表响应携带统计并供轮询复用

`GET /api/tasks/` 的响应 MUST 同时返回 `stats` 字段，字段口径 MUST 与 `GET /api/tasks/stats/` 一致，并 MUST 基于当前用户全部可见任务统计，MUST NOT 受列表的 workflow 或 status 筛选影响。任务页在列表响应已包含 `stats` 时 MUST 直接复用该统计，MUST NOT 在同一轮询周期额外请求独立统计接口；响应缺少 `stats` 时 MAY 回退到统计接口。列表单次请求 SQL MUST 仍不超过 5 条，`tasks[]` 的字段与取值 MUST 保持不变，独立统计接口 MUST 保留可用。

#### Scenario: 列表响应带完整统计

- **WHEN** 用户请求 `GET /api/tasks/`
- **THEN** 响应同时包含 `tasks`、`workflows` 与 `stats`
- **AND** `stats` 的 `total`、`running`、`pending` 等字段与 `GET /api/tasks/stats/` 口径一致
- **AND** 单次请求 SQL 条数不超过 5

#### Scenario: 筛选不影响统计口径

- **WHEN** 用户以 `workflow_id` 或 `status` 筛选任务列表
- **THEN** 返回的 `stats` 仍统计该用户全部可见任务
- **AND** 与直接请求 `GET /api/tasks/stats/` 的结果一致

#### Scenario: 前端轮询复用列表统计

- **WHEN** 任务页在运行态轮询且列表响应包含 `stats`
- **THEN** 页面更新统计卡片
- **AND** 不再额外调用 `GET /api/tasks/stats/`

#### Scenario: 缺少统计字段时兼容回退

- **WHEN** 列表响应没有 `stats` 字段
- **THEN** 页面按既有逻辑调用统计接口补齐统计
