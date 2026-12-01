# 迁移演练：fold-agent-config-into-assistant

- 备份：`temps/backup_before_fold_agent.sql`（6,450,682 bytes）
- 预检：助手 5、`AIRole` 4、`AIRoleKind` 4；`role_id` 孤儿 0；已发布但无模型 0。
- 前滚：`0092` 加字段 → `0093` 回填 → `0094` 删 `role_id` 与两张旧表。
- 反演：`migrate ai_assistant 0091` 成功；旧表重建、`role_id` 恢复。
- 还原：备份用 `mysql --binary-mode --default-character-set=utf8mb4` 整库还原，`ai_roles` / `ai_role_kinds` 各 4 条、助手 5 条。
- 再前滚：重新应用 `0092`–`0094`，助手 5 条；`no_model=0`、`published=2`；类型/模型与预检一致；旧表不存在。
- 结论：迁移可前滚、可反演；反演后必须用备份还原再前滚，因为 `0093` 的数据源是旧角色表。
