## ADDED Requirements

### Requirement: 会话列表分页

会话列表接口在传 `limit` 时 MUST 返回 `{sessions, has_more}` 并支持 `offset`；不传 `limit` MUST 保持数组兼容。会话台 MUST 首屏只取 50 条，MUST 在还有更多时提供「加载更多会话」；追加 MUST 不重复已有会话。搜索 MUST 重置到第一页，周期刷新 MUST 保留已加载数量。

#### Scenario: 首屏分页

- **WHEN** 用户有 120 个会话
- **THEN** 首屏只显示最近 50 个
- **AND** 底部出现「加载更多会话」

#### Scenario: 追加下一页

- **WHEN** 用户点击「加载更多会话」
- **THEN** 追加后 50 个
- **AND** 已有会话不重复

#### Scenario: 搜索后分页

- **WHEN** 用户搜索关键词
- **THEN** 从第一页重新加载
- **AND** 结果仍可分页
