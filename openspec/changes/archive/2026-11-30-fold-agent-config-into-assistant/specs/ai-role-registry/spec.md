## REMOVED Requirements

### Requirement: 角色记录只描述角色本身
**Reason**: Agent 字段改为由 `AIAssistant` 自身持有，不再存在独立角色注册表。
**Migration**: 由 `assistant-agent-config` 的“助手持有 Agent 字段”承接；历史 `AIRole` 数据在迁移中复制到助手。

### Requirement: role_id 以日期为前缀生成且全表唯一
**Reason**: 助手不再引用 `role_id`，该标识不再需要生成与保持。
**Migration**: 读取路径改用 `assistant_id`；历史值不再使用。

### Requirement: 角色名称全表唯一
**Reason**: 角色名称不再存在，助手使用自身的 `display_name`。
**Migration**: 无；名称唯一性由助手名片既有规则处理。

### Requirement: 角色列表与创建接口
**Reason**: `/api/ai/roles/` CRUD 随角色注册表一起退役。
**Migration**: 前端改调 `/api/ai/assistants/` 与 `/api/ai/model-options/`；历史调用方删除。

### Requirement: 角色详情、更新与删除接口
**Reason**: 同上，角色详情/更新/删除不再存在。
**Migration**: 使用助手名片的详情/更新/删除接口。

### Requirement: 角色响应字段与鉴权
**Reason**: 角色响应字段不再存在。
**Migration**: 助手响应改为下发 `model_config_id`、`model_name`、`agent_kind`、`system_prompt`。

### Requirement: 配置类型标签存放在独立关联表
**Reason**: `AIRoleKind` 表删除，类型改为 `AIAssistant.agent_kind`。
**Migration**: 每条角色的唯一类型在数据迁移中写入对应助手的 `agent_kind`。

### Requirement: 类型取值与唯一性
**Reason**: 类型不再存放在独立关联表，也不再按角色唯一约束。
**Migration**: 取值仍限定 `executor` / `verifier` / `planner`，由助手字段校验。
