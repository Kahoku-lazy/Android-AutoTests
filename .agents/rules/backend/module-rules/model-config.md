# model-config

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 拥有 `ai_model_configs` 与来源连接表 `ai_model_sources`（凭证连接配置）。助手、工作流、使用名单、检索设置和评测都不在这里。
- 不 import `ai_assistant`、`knowledge_search` 或任何其他业务 App。名片和检索设置用 `PROTECT` 外键拒绝删除，由数据库执行，不在本 App 反向查询。使用名单是对方的 `CASCADE`，配置真正删除时名单跟着删除。
- 只保存密钥环境变量名，不保存密钥明文。
- Agent 的模型选择面不在本 App。`GET /api/ai/model-options/` 由 `ai_assistant` 提供，并按使用名单过滤。
- 旧路径 `/api/ai/model-configs/` 保持 404，不留重定向。
- 配置行同时承载实现参数与能力声明：`parameters` 按凭证模型类的官方 `Parameters` 校验（未知字段拒绝），`input_types` 为 `null` 时由模型卡片推导、显式值覆盖卡片；`model_class` 为空表示用凭证默认实现。来源保存 AgentScope `credential_type`、非密钥连接字段与密钥环境变量名；本 App 可使用 AgentScope 凭证 schema/模型卡片查询，但不得 import `engines.ae_harness`（能力探测走 HTTP，密钥从环境变量读）。
