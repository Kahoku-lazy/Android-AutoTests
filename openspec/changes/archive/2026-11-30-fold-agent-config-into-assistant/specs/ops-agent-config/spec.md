## REMOVED Requirements

### Requirement: Agent 配置列表的分页与间距
**Reason**: 运营不再提供全局 Agent 配置列表页。
**Migration**: 运营侧只保留用户管理与模型配置；Agent 字段在助手配置弹窗中维护。

### Requirement: Agent 配置列表展示类型列
**Reason**: 列表页删除。
**Migration**: 类型改为助手配置弹窗中的单选字段。

### Requirement: 类型随配置保存与编辑
**Reason**: 类型不再作为全局 Agent 配置字段单独保存。
**Migration**: 类型随助手保存，迁移时从 `AIRoleKind` 复制一次。

### Requirement: 删除被引用的 Agent 配置必须拒绝
**Reason**: 不再有可删除的全局 Agent 配置。
**Migration**: 删除助手时按助手自身记录处理；模型删除由模型目录的引用保护承担。
