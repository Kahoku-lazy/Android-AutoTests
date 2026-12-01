## ADDED Requirements

### Requirement: 首屏活动随统计接口返回

统计接口的响应 MUST 包含 `recent_activities` 字段，给出最近的平台活动列表（默认 10 条），供时间线首屏直接渲染。前端首屏 MUST NOT 再单独请求活动端点。`GET /api/dashboard/activities/` MUST 保留，只承担「查看历史」的翻页请求，其参数与返回结构不变。

#### Scenario: 首屏一次请求拿全

- **WHEN** 打开仪表盘首屏
- **THEN** 只发出一次 `/api/dashboard/stats/` 请求
- **AND** 响应中的 `recent_activities` 用于渲染最近活动列表

#### Scenario: 历史翻页仍走活动端点

- **WHEN** 用户点击「查看历史」并翻页
- **THEN** 请求 `/api/dashboard/activities/`，携带 `offset` 与 `limit`
- **AND** 返回结构与该端点改造前一致
