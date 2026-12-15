## Context

现状有三处分散的模型创建逻辑：聊天模型在引擎内按 `provider` 分派到 OpenAI / DeepSeek / DashScope 三套实现；向量模型由知识库侧单独构造并只允许 `dashscope`；语音模型由凭证能力表构造但配置页把它们与聊天割裂开。厂商、密钥环境变量名与默认 BASE_URL 也分别硬编码在前端常量、后端校验与引擎分支中。需求与行为边界见 proposal.md 与 specs/。

## Goals / Non-Goals

**Goals:**

- 来源、密钥环境变量名、BASE_URL 与适用的模型类型统一存进数据库，配置页只通过来源下拉读取并回填。
- 五条聊天配置统一为 OpenAI 兼容协议；聊天、语音、向量在运行时共用一个模型创建入口。
- 既有配置无损迁移，向量与实时语音的 BASE_URL 口径一并修正。

**Non-Goals:**

- 不提供来源预置的页面增删改；三条来源由迁移写入，页面只读。
- 不把 `realtime` 的 Qwen-Omni 模型改为 OpenAIRealtimeModel，仍走 DashScope 原生实时适配器。
- 不改变模型使用名单、助手发布版本冻结口径、模型费用记账口径。
- 不新增其他厂商（如 Anthropic、Gemini）或新的模型类型。

## Decisions

### 1. 来源预置独立成只读表

新增 `AIModelSource`，字段为 `name`（唯一）、`api_key_env`、`base_url`、`kinds`（JSON 数组）与 `sort_order`，表名 `ai_model_sources`。数据迁移写入 `DASHSCOPE`、`DEEPSEEK`、`TESTLLM` 三条记录及固定顺序。`AIModelConfig.source` 保存来源名，同时保留已派生的 `provider` / `api_key_env` / `base_url` 字段，运行时仍可用现有 DTO 读取；这样不需要更改助手、工作流与观测的消费接口。

考虑过的备选：只靠现有 `provider` 字段承载来源名；但聊天统一为 `provider=openai` 后无法区分 DASHSCOPE / DEEPSEEK / TESTLLM，也无法表达非聊天类型的来源映射。只在前端硬编码三个来源；违背“写入数据库、通过下拉获取”的要求。

### 2. 来源与模型类型决定 provider 与模型实现

服务端按下表派生 `provider`，请求只接收 `source`：

| 模型类型 | DASHSCOPE | DEEPSEEK | TESTLLM |
| --- | --- | --- | --- |
| chat | openai | openai | openai |
| tts | dashscope | 不支持 | 不支持 |
| asr | dashscope | 不支持 | openai |
| realtime | dashscope | 不支持 | 不支持 |
| embedding | dashscope | 不支持 | 不支持 |

DASHSCOPE 预置 BASE_URL 使用 `https://dashscope.aliyuncs.com/compatible-mode/v1`：聊天与 OpenAI 兼容调用使用其 HTTP 地址；实时适配器按 AgentScope 的规则从主机名推导 `wss://.../api-ws/v1/realtime`；语音/向量仍由 DashScope 凭证对应的模型类处理。DEEPSEEK 预置为 `https://api.deepseek.com`，TESTLLM 预置为 `https://test-llm.lanjingerp.com/v1`。

`ModelConfigSerializer` 新增 `/api/model-configs/sources/` 读取通道；模型配置的创建/更新请求改为提交 `source`，`provider` / `api_key_env` / `base_url` 由服务端从来源表派生并拒绝手工提交，这是对模型配置写接口的 **BREAKING** 变更。`ModelDiscoverSerializer` 同样改为提交 `source`，发现逻辑只读取来源的 `api_key_env` 与 `base_url`，移除 provider 与密钥环境变量的硬绑定校验。

### 3. 引擎侧共用一个模型创建入口

在 `engines/ae_harness/` 顶层新增模型工厂模块，由 `agents/models.py` 与 `knowledge/models.py` 共同调用（顶层模块不导入任何子包，避免 `knowledge` 与 `agents` 互相依赖）。工厂负责：

1. 按 provider 与 `api_key_env` 从环境读取密钥，构造 AgentScope 凭证（`CredentialFactory`）；chat 无论来源为何都强制使用 OpenAI 凭证。
2. 按 `model_kind` 通过凭证的模型类发现方法取候选实现，按 `model_class` 过滤，未指定时取默认实现；chat 的 OpenAI Chat Completions 实现继续使用现有网关包装类、思考态拒绝守卫与格式化器。
3. 统一传入 `model_name`、`parameters`、`dimensions`、`stream` 等族参数；语音/实时模型的 `voice` 若在参数类中存在且未显式给出，则用配置行 `voice` 补齐。

知识库侧 `EmbeddingModelSpec` 不再写死 `dashscope`，允许 `base_url` 与 `parameters` 并把它们透传到统一工厂；`backend/apps/knowledge_search/retrieval.py` 从模型目录 DTO 取 `provider`、`api_key_env`、`base_url`、`parameters`、`dimensions`。这样 DASHSCOPE 向量模型仍得到 DashScope 实现，未来 TESTLLM 如开放向量类型也无需再写第二套构造逻辑。

### 4. 配置页只操作来源

`ModelEditorDrawer` 打开时调用来源列表接口，按当前 `model_kind` 过滤 `kinds` 后渲染来源下拉；来源选项文案与顺序完全来自接口返回，不在前端维护来源名、密钥名或地址映射。模型类型与厂商（来源）下拉并排一行，页面不显示密钥环境变量与 API 地址字段；选择来源后由接口绑定的 `api_key_env` 与 `base_url` 在保存时由服务端落库，提交只发送 `source` 与模型自身字段。参数控件与能力控件各自在子组件内补齐网格样式并并列一行；模型名称行的删除键改为通用符号「✕」。列表首列副行的来源使用配置行的 `source`，缺失时回退 `provider`。

切换模型类型沿用现有规则：当前来源仍支持则保留，否则回退到该类型来源列表第一项；编辑历史配置时同样归一。前端不再做手工 URL 校验与地址输入，服务端以来源表兜底。

### 5. 既有数据迁移

同一次迁移中：

- 对全部聊天行：按 `api_key_env` / `base_url` 匹配来源写入 `source`（TESTLLM / DEEPSEEK / DASHSCOPE），`provider` 统一改为 `openai`，并确保 `api_key_env` 与 `base_url` 等于对应来源预置。
- 对非聊天行：`DASHSCOPE` 来源统一写入 `source=DASHSCOPE`、`provider=dashscope`、`api_key_env=DASHSCOPE_API_KEY`、`base_url` 为 DASHSCOPE 预置地址（实时语音由旧 `wss://` 地址归一为 HTTP(S) 预置地址，向量不再为空）；无法匹配来源的历史行按所属类型默认来源补齐。
- 迁移前备份 `ai_model_configs` 的受影响行；回滚迁移可将来源字段与 provider 恢复为迁移前值并删除来源表。

## 模块防火墙自检

- 跨 App import：仅保留 `knowledge_search` 通过 `model_config.api.get_model_config()` 只读读取模型目录；不新增 service/模型内部 import。
- 写库：来源预置与模型配置的 INSERT/UPDATE/DELETE 全部收敛在 `model_config.api` / 迁移中；`engines/` 不 import Django 或 apps。
- 引擎边界：统一模型工厂放在 `ae_harness` 顶层，不引入 `knowledge`/`agents` 之间的包间依赖；`backend/` 仍通过注入的配置字典调用引擎。
- 前端：只调用 REST 接口，不直连数据库；不新增跨模块调用。

### 6. 凭证化来源与模型卡片驱动

`AIModelSource` 改为保存 `credential_type`、`api_key_env` 与 `connection`（`base_url`、`host`、`organization`、`websocket_url`、`api_host` 等非密钥字段），通过 `agentscope.credential.CredentialFactory` 的 schema 校验连接字段，通过凭证类的模型族 getter 计算可用 `kinds`。来源提供运营 CRUD；删除被模型配置引用的来源时拒绝，来源修改后同步引用它的模型配置派生字段。

`model_config` 提供凭证目录与模型目录：凭证目录来自 `CredentialFactory.list_schemas()`，隐藏 `api_key` 等敏感字段并标记是否需要密钥；模型目录按来源凭证与模型类型枚举模型类、模型卡片、`parameter_schema`、`input_types`、`context_size`、`dimensions`。模型配置前端据此动态渲染模型类、模型名、参数和能力，参数校验按对应模型类的 `Parameters` 完成。

### 7. 运行时模型工厂按凭证与模型类选择

引擎模型工厂接收 `credential_type`（或由 `provider` 推导）、非密钥 `connection`、`model_class`、`model_kind` 与模型参数；通过 `CredentialFactory.from_dict` 构造凭证（有 `api_key` 字段的凭证才从环境变量读取密钥），通过凭证模型族 getter 选模型类，按模型类选择 OpenAI/DeepSeek/DashScope/Anthropic/Gemini/MiniMax/Moonshot/Ollama/Volcengine/xAI formatter。聊天不再强制 OpenAI；OpenAI 兼容来源使用 `openai_credential`，其余凭证据 AgentScope 原生实现创建。

后端运行时统一在 `ModelConfigDTO.runtime_spec()` 组装 `RuntimeModelSpec`，助手快照、工作流角色绑定与知识库嵌入配置都通过它传递 `credential_type`、`connection`、`model_class`、`parameters`、`input_types`、`dimensions` 等字段；引擎保持不读数据库、不依赖 Django。

## Risks / Trade-offs

- [DeepSeek 直连经 OpenAIChatModel 调用可能与专用 DeepSeekChatModel 在 thinking 参数/响应字段上存在差异] → 保留现有思考态拒绝守卫与 OpenAI 兼容格式化器；发布前对两条 DeepSeek 配置做一次真实连通与工具调用验证，参数变化按 OpenAI 参数口径保存。
- [模型配置写接口改为 `source` 后旧调用方会失败] → 平台内只有运营页调用；同步更新前端、接口文档基线 `openspec/openapi.yaml` 与相关接口测试，并在提交说明标注破坏性变更。
- [DASHSCOPE 实时语音旧地址是 `wss://`，迁移后变为 HTTP(S) 预置地址] → 按 AgentScope 2.0.12 `_realtime_url` 的推导规则验证生成的 WebSocket 地址与旧地址一致。
- [向量检索链路改走统一工厂可能影响 Index 与计费] → 保留 `create_embedding_model` 的 `api_key_env` / `dimensions` 返回口径；执行知识库检索与索引灰盒用例，确认用量事件仍按密钥环境变量记账。
- [来源表只读、页面不能维护] → 由迁移/数据变更更新；后续如需运营维护，另立变更单增加管理接口。
