# model-config

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 只拥有 `ai_model_configs`。助手、工作流、使用名单、检索设置和评测都不在这里。
- 不 import `ai_assistant`、`knowledge_search` 或任何其他业务 App。名片和检索设置用 `PROTECT` 外键拒绝删除，由数据库执行，不在本 App 反向查询。使用名单是对方的 `CASCADE`，配置真正删除时名单跟着删除。
- 只保存密钥环境变量名，不保存密钥明文。
- Agent 的模型选择面不在本 App。`GET /api/ai/model-options/` 由 `ai_assistant` 提供，并按使用名单过滤。
- 旧路径 `/api/ai/model-configs/` 保持 404，不留重定向。
