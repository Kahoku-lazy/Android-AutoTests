# model_config · 平台模型目录

> 归属模块：`backend/apps/model_config` ｜ 类型：模块功能开发说明
> 代码真相源：`backend/apps/model_config/models.py`、`api.py`、`services/`、`views.py`、`urls.py`
> 上级约束：`backend/AGENTS.md` ｜ 模块索引：`backend/apps/AGENTS.md`

## 职责

平台级**模型目录**：集中登记模型来源与连接参数，供助手、知识库检索、评测与仪表盘只读消费。

- 拥有 `AIModelConfig`（表名 `ai_model_configs`）：`provider`、`api_key_env`、`api_protocol`、
  `model_name`、`model_kind`、`voice`、`dimensions`、`base_url`。
- 只保存**密钥环境变量名**，不保存密钥明文。
- 不拥有助手、工作流、使用名单、检索设置或评测。

## 接口（`/api/model-configs/`，全部带尾斜杠）

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `model-configs/` | 运营 | 全量列表；`?model_kind=` 过滤 |
| GET | `model-configs/<id>/` | 运营 | 单条详情 |
| POST | `model-configs/` | 运营 | 新建；`(api_key_env, model_name)` 唯一 |
| PATCH | `model-configs/<id>/` | 运营 | 部分更新；模型类型切换仍按原有页面规则 |
| DELETE | `model-configs/<id>/` | 运营 | 有引用时拒绝；见下 |
| POST | `model-configs/discover/` | 运营 | 拉取厂商可用模型名 |

Agent 选择面不在这里：`GET /api/ai/model-options/?model_kind=chat` 由 `ai_assistant` 提供，
按使用名单过滤，运营与超级管理员不受名单限制。

## 删除保护

删除只调用 `config.delete()` 并捕获 `ProtectedError`：

- `AIAssistant.model_config`、`ModelUseGrant.model_config`（`ai_assistant`）与
  `RetrievalSettings.embedding_model`（`knowledge_search`）在各自模型上声明外键。
- `model_config` 不 import `ai_assistant` / `knowledge_search`，反向检查由数据库完成。
- 消息用 `protected_objects` 的 `_meta.verbose_name` 与 `str(obj)` 生成；`ModelUseGrant` 随模型级联删除。

## 写库与依赖

- 写操作只在 `api.py` / `services/`；View 只做权限与分发。
- 读方向：`ai_assistant`、`knowledge_search`、`dashboard`、`ops_console` → `model_config.api`。
- `model_config` 只依赖 `engines.backend_bridge`（discover）与 `backend.shared.users`（权限），
  **禁止**反向 import 任何业务 App。

## 迁移口径

`AIModelConfig` 的表名不变，state 由 `ai_assistant` 搬到本 App：

- `model_config.0001_initial`：`SeparateDatabaseAndState` 只建 state，不建表。
- `ai_assistant.0091_move_aimodelconfig_to_model_config`：重指旧 `AIRole` / `ModelUseGrant` 外键，
  再删除旧 state。
- `knowledge_search.0006_retrieval_settings_embedding_model_fk`：列 `embedding_model_id`
  改名为 `embedding_model` 并加 `PROTECT` 外键。

## 测试

`tests/model_config/api/`：模型 CRUD、权限、删除被 Agent/检索引用时拒绝、名单级联、
旧 `/api/ai/model-configs/` 404。
