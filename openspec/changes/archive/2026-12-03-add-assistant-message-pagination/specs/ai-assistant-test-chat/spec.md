## ADDED Requirements

### Requirement: 长会话消息按游标分页

对话详情 MUST 支持 `limit` 与 `before` 查询参数：返回不晚于 `before` 的最近 `limit` 条消息，按时间正序排列，并返回 `has_more` 与 `next_before`。MUST NOT 在传 `limit` 时返回全部消息。不传 `limit` 时 SHOULD 保持全量返回，兼容旧对话页。会话台 MUST 首屏只取最近一页，MUST 提供「加载更早消息」入口；轮询 MUST 按消息 `id` 去重合并，MUST NOT 丢掉已加载的更早消息。

#### Scenario: 首屏只加载最近消息

- **WHEN** 会话有 60 条消息，会话台打开
- **THEN** 首屏只显示最近 50 条
- **AND** 出现「加载更早消息」

#### Scenario: 上翻补页

- **WHEN** 用户点击「加载更早消息」
- **THEN** 按 `next_before` 取上一页
- **AND** 新消息拼在已有消息前面
- **AND** 已加载消息不重复

#### Scenario: 轮询不覆盖历史页

- **WHEN** 用户已上翻加载更早消息，轮询返回最新一页
- **THEN** 新消息按 `id` 合并
- **AND** 已加载的更早消息仍保留
