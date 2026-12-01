# 依赖方向变更申请

## 改什么

新增 `backend/apps/model_config`，由它拥有 `AIModelConfig` 的表、迁移与 CRUD；`ai_assistant`、`knowledge_search`、`dashboard`、`ops_console` 改为依赖 `model_config.api` 或字符串外键。

## 为什么必须改

模型配置当前与 Agent、助手、发布、评测混在 `ai_assistant`，并与 `knowledge_search` 形成删除保护的隐式双向依赖。模型目录需要独立成域，删除保护改由数据库外键承担。

## 影响面

- 后端：`AIModelConfig` state 从 `ai_assistant` 搬到 `model_config`；`AIRole`、`ModelUseGrant` 外键重指；`RetrievalSettings.embedding_model` 改为 `PROTECT` 外键；旧 `/api/ai/model-configs/` 退役。
- 前端：运营模型页、运营 Agent 页模型下拉、知识库模型弹窗改端点；页面与路由不变。
- 规格/测试：新增 `model-config-catalog`，修改 `model-use-grant`；配置用例迁 `tests/model_config`。
- 依赖方向：新增 `ai_assistant` / `knowledge_search` / `dashboard` / `ops_console` → `model_config` 单向依赖；`model_config` 不反向依赖业务 App。

## 怎么回退

- 迁移前已备份 MySQL：`temps/backup_before_model_config.sql`。
- 代码回退：恢复旧 `AIModelConfig` 定义与旧 `/api/ai/model-configs/`，三个前端调用方改回旧路径。
- 数据库回退：优先用备份恢复；若只回退检索外键，可反向执行 `knowledge_search.0006`（列名与类型回退）。

## 确认

需求方于 2026-11-30 在本会话中明确要求 `apply` 本变更，作为对上述依赖方向调整的确认。
