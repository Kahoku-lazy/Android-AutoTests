# model-config

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 拥有 `ai_model_configs` 与来源连接表 `ai_model_sources`（凭证连接配置）。助手、工作流、使用名单、检索设置和评测都不在这里。
- 不 import `ai_assistant`、`knowledge_search` 或任何其他业务 App。名片和检索设置用 `PROTECT` 外键拒绝删除，由数据库执行，不在本 App 反向查询。使用名单是对方的 `CASCADE`，配置真正删除时名单跟着删除。
- 密钥有两种来源：既有环境变量来源只保存 `api_key_env` 名；快速创建来源保存 `api_key_encrypted` 密文与最多末四位的 `api_key_hint`，并用 `PROVIDER_API_KEY#随机串` 作为非敏感引用标签。MUST NOT 保存密钥明文，接口、日志与运行时快照 MUST NOT 返回/携带明文或密文。解密按当前 `SECRET_KEY` 与 `SECRET_KEY_FALLBACKS` 依次尝试；全部失败只记不含明文/密文的告警。
- Agent 的模型选择面不在本 App。`GET /api/ai/model-options/` 由 `ai_assistant` 提供，并按使用名单过滤。
- 旧路径 `/api/ai/model-configs/` 保持 404，不留重定向。
- `AIModelConfig.source` 是指向 `AIModelSource` 的真外键（列 `source_id`，`PROTECT`，`related_name="configs"`），唯一约束为 `(source, model_name)`。配置表 MUST NOT 存 `api_key_env` / `base_url`，这两个值以及 `credential_type`、`connection` 只从来源派生，DTO 继续输出兼容字段；不得再引入应用层同步函数回写配置。来源字段、密钥加解密与 `resolve_secret` 继续由来源表保存，来源不对外提供 CRUD 或管理界面。删除最后一条引用时只清理带密文、无其他引用的快捷生成来源；历史 env 来源不自动删除。调用方 MUST NOT 在事件循环线程直接跑 `resolve_secret` 的同步 ORM，注册的解析器需把 ORM 查询放到非异步线程。
- 新建与快捷更新只接受 `chat` / `embedding`。`provider` 是用户可改写的「厂商名称」（≤32、不含空白与 `#`，空值回退协议默认值），只作展示与身份，MUST NOT 用于计费归属或替代 `credential_type` 决定运行时实现。`model_kind` 编辑只读不可改，`model_class` 由服务端按 `credential_type + model_kind` 取默认实现（OpenAI 兼容聊天固定为 `openai_chat`）；协议不变且历史配置保存了非默认实现时才保留原值。`parameters` 按最终生效实现的 AgentScope `Parameters` 校验（未知字段拒绝）；`input_types` 由主表单声明并可在编辑态修改，至少一项，不再由模型卡片覆盖。
- 快速新建的 `discover` 保存前预览只用本次用户提交的 `credential_type/base_url/api_key/model_kind` 走 HTTP 模型列表请求；上游响应异常或结构不符时降级为 `source="manual"`，不得抛 500；目录接口默认按 `credential_type + model_kind` 查询默认实现的卡片与 `parameter_schema`，编辑态可带可选的 `model_class` 查询历史保留实现，不按 `source` 分支。`quick-create` 与 `quick-update` 均在同一事务内创建/更新内部来源与配置。`quick-update` 修改连接字段时，若原来源仍被其它模型配置引用，MUST 为当前模型分叉独立来源，不得改动共享原来源；独占来源才原地更新；只改展示名、模型名或参数不分叉；未改变地址时兼容遗留空地址。运行时密钥由 `AppConfig.ready` 注册的解析器按引用从数据库解密；本 App 只通过 `engines.backend_bridge` 暴露的入口注册解析器，不直接 import `engines.ae_harness`。
