## Why

当前聊天模型配置沿用的是分散在代码里的厂商、密钥环境变量名与 BASE_URL 对应关系，五条聊天配置也仍分别走 openai / deepseek 两套创建分支；语音与向量模型又各自走独立的创建入口，运营配置时无法从数据库统一选择接入来源。需要把来源、密钥环境变量名与 BASE_URL 收口到数据库，并让聊天、语音、向量共用同一套模型创建方法。

## What Changes

- 新增平台级只读「模型来源」预置表，种子写入 `DASHSCOPE`、`DEEPSEEK`、`TESTLLM` 三条记录，每条记录包含密钥环境变量名与 BASE_URL；提供只读接口供模型配置页下拉读取。
- 模型配置新增 `source` 字段，配置页用「来源」下拉选择接入点，选中后自动回填并落库 `api_key_env`、`base_url`；不再手工输入厂商、密钥环境变量名与 BASE_URL。**BREAKING**：模型配置新建/更新请求改以 `source` 为来源选择，`provider`、`api_key_env`、`base_url` 由服务端派生并拒绝手工提交。
- 聊天类模型统一走 OpenAI 兼容协议：五条既有聊天配置迁移为 `provider=openai`，保留各自来源与接入地址；DASHSCOPE / DEEPSEEK / TESTLLM 三个来源在聊天类型下都通过 OpenAI 兼容的聊天模型实现创建。
- 聊天、语音、向量模型创建收口为同一个创建入口：按模型类型与 provider 从 AgentScope 凭证解析对应模型实现，向量检索链路与聊天/语音共用同一套模型构造逻辑；`DASHSCOPE` 来源覆盖语音与向量类型，`DEEPSEEK` 仅聊天，`TESTLLM` 覆盖聊天与语音识别。
- 迁移既有非聊天配置的 `source`、`provider`、`api_key_env` 与 `base_url`：语音与向量归入 `DASHSCOPE`，实时语音的 BASE_URL 统一为 DASHSCOPE 的 HTTP(S) 兼容地址（由 AgentScope 实时适配器推导 WebSocket 地址），向量配置不再清空 BASE_URL。
- 模型配置列表的模型副行优先展示来源名（`DASHSCOPE` / `DEEPSEEK` / `TESTLLM`），编辑抽屉按来源回显。
- 来源升级为 AgentScope 凭证连接配置：支持新增、修改、删除来源，按凭证 schema 校验连接字段，按凭证模型族能力计算可用模型类型；密钥只存环境变量名。
- 新增凭证 schema 与模型目录接口：从 AgentScope 读取内置凭证类型、模型类与模型卡片，前端动态渲染模型类、模型名、参数、能力、上下文窗口、维度与音色。
- 模型工厂取消聊天强制 OpenAI，按凭证类型、模型类型与 `model_class` 选择 AgentScope 原生模型实现与 formatter；支持 OpenAI 兼容端点、Ollama 与 AgentScope 内置主流厂商凭证。
- 后端统一产出 `RuntimeModelSpec`，助手、工作流、知识库与引擎共享；模型配置的完整连接字段与模型类传到引擎。

## 关联文档

无直接关联需求编号；本变更来源于用户要求统一聊天/语音/向量模型创建方式，并把来源对应的密钥环境变量名与 BASE_URL 写入数据库后通过下拉选择。

## Capabilities

### New Capabilities

无

### Modified Capabilities

- `model-config-catalog`: 模型目录新增 `source` 与只读来源预置；聊天统一 OpenAI 协议；聊天/语音/向量统一模型创建入口；既有配置迁移口径。
- `ops-model-config`: 模型配置页的来源下拉、自动回填、按类型限定来源、列表与编辑回显、向量/语音配置的接入地址口径。

## Impact

- 后端：`backend/apps/model_config`（模型、序列化器、视图/路由、DTO、服务、迁移）、`backend/apps/knowledge_search/retrieval.py`（传递向量模型 BASE_URL 与参数）。
- 引擎：`engines/ae_harness`（统一模型工厂、按凭证/模型类创建、知识库向量模型配置与构造）、`engines/backend_bridge`（透传 `credential_type`/`connection`/`model_class`，模型发现与来源密钥解耦）。
- 前端：`frontend/src/modules/ops-console`（常量、类型、API、模型编辑抽屉、列表身份与地址展示）。
- 接口：`/api/model-configs/` 增加 `source` 与 `GET /api/model-configs/sources/`；`/api/model-configs/discover/` 支持来源解析。
- 数据：新表与种子数据；既有 `ai_model_configs` 聊天行统一 `provider=openai` 并补齐 `source`。
- 测试：`tests/model_config/**`、`frontend/tests/ops-console/**` 及相关接口/契约守护用例。
