## ADDED Requirements

### Requirement: 统计接口的条件请求

`GET /api/dashboard/stats/` SHALL 在响应头返回 `ETag`，其值 MUST 只由响应内容决定（同一内容必得同一 `ETag`）。请求带 `If-None-Match` 且与当前内容一致时，接口 MUST 返回 304 且响应体为空，MUST NOT 重复序列化聚合结果。前端收到 304 时 MUST 跳过响应映射与状态写入。

#### Scenario: 内容未变时不回传响应体

- **WHEN** 客户端携带上一次响应给出的 `If-None-Match` 再次请求统计接口，且期间没有数据变化
- **THEN** 接口返回 304
- **AND** 响应体为空

#### Scenario: 内容变化后返回新内容

- **WHEN** 数据发生变化后客户端携带旧的 `If-None-Match` 请求
- **THEN** 接口返回 200 与新的 `ETag`
- **AND** `If-None-Match` 与新内容不一致

### Requirement: 聚合复用与单飞

同一进程中，同一 `(user_id, 是否运营)` 的统计请求 MUST 在窗口内复用上一次聚合结果；窗口默认 30 秒，MUST 不小于前端的 30 秒轮询间隔。窗口内并发的多个未命中请求 MUST 只触发一次聚合，其余请求 MUST 等待并复用该次结果。不同用户的请求 MUST NOT 共用聚合结果。

#### Scenario: 窗口内重复请求不再聚合

- **WHEN** 同一用户在聚合窗口内连续请求两次统计接口
- **THEN** 第二次请求不执行聚合查询
- **AND** 两次响应的 `last_updated` 相同

#### Scenario: 并发未命中只聚合一次

- **WHEN** 同一用户在窗口过期后同时发起三个统计请求
- **THEN** 聚合只执行一次
- **AND** 三个响应内容一致

#### Scenario: 用户之间不串味

- **WHEN** 两个用户在同一窗口内先后请求
- **THEN** 各自拿到与自己身份一致的 `cases.breakdown` 与 `ops` 字段
