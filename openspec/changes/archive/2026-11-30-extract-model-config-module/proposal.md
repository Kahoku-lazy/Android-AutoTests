## Why

模型配置目前由 `ai_assistant` 拥有：表、迁移、CRUD 端点、删除保护都与 Agent、助手、发布、评测混在同一个 app 里。模型还同时服务知识库检索，导致配置模块与使用方互相 import（`ai_assistant ↔ knowledge_search` 的删除保护环）。需要把“平台模型目录”抽成独立域，让 AI、检索、运营只读或经其 API 访问，并把删除保护落到数据库外键。

## What Changes

- 新增 `backend/apps/model_config`，拥有 `AIModelConfig`（表名 `ai_model_configs` 不变）。
- 模型 CRUD 与 discover 端点迁到 `/api/model-configs/`；旧 `/api/ai/model-configs/` 退役（**BREAKING**）。
- `AIRole.model_config`、`ModelUseGrant.model_config` 的外键目标改为 `model_config.AIModelConfig`；`RetrievalSettings.embedding_model_id` 从普通整数改为 `PROTECT` 外键。
- 模型删除保护改为数据库外键：`model_config` 只捕获 `ProtectedError`，不反向 import `ai_assistant` / `knowledge_search`。
- 新增 `GET /api/ai/model-options/?model_kind=chat`：给 Agent 选择面返回“本人名单内、chat 类”的模型；超级管理员不受名单限制。
- 新建模型不再写 `ModelUseGrant` 行；超级管理员通过“特权绕过”获得访问，普通用户仍需显式授权。
- 运营模型页 `frontend/src/modules/ops-console/model-configs.vue` 行为不变，只换 API 路径；运营 Agent 页本阶段保留。
- 模型类型不可变、Agent 折叠进助手、助手表单改造**不在本变更**；由后续变更 `fold-agent-config-into-assistant` 承担。

## 关联文档

无 PRD。本次为配置域拆分与访问口径调整，需求来源为本轮对话结论；Phase 2（Agent 折叠进助手）另立变更。

## Capabilities

### New Capabilities

- `model-config-catalog`: 平台模型目录的归属边界、CRUD 与 discover、选择面只读接口、删除保护，以及“只保存密钥环境变量名、不保存明文”的约束。

### Modified Capabilities

- `model-use-grant`: 新建模型的默认可用范围改为“超管特权绕过 + 普通用户显式授权”，并明确超级管理员不受空名单限制。

## Impact

- 后端：新增 `backend/apps/model_config`；`backend/apps/ai_assistant` 移除模型表、服务、视图、路由与迁移 state；`knowledge_search` 改外键与只读 API；`dashboard` 计数改读模型目录；`ops_console` 名单接口仍调 `ai_assistant.api`（名单不随模型目录迁移）。
- 前端：`ops-console/api.ts` 的模型路径改为 `/model-configs/`；`ai-assistant` 与 `knowledge-search` 的模型列表改调新端点或只读接口；页面与路由不变。
- 迁移：`AIModelConfig` state 搬家（`SeparateDatabaseAndState`）、两处外键重指、`RetrievalSettings` 整数改外键；需数据预检与迁移演练。
- 测试与文档：模型配置用例迁到 `tests/model_config`；更新 `ops-model-config`、`model-use-grant`、`knowledge-retrieval-settings` 的引用；新增模块文档与 AGENTS 索引。
- 依赖方向：`ai_assistant` / `knowledge_search` / `ops_console` / `dashboard` → `model_config` 单向；`model_config` 不 import 任何业务 app。按根 `AGENTS.md` 第 4 条需提依赖方向变更申请。
