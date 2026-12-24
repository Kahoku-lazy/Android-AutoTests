# usage-ledger

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 只写 `ai_usage_records`。不修改任务、语音或其他业务表。
- 任务与语音入账失败只记日志，不影响任务终态或语音会话。
- 价目未收录时 token 照记，费用写 0。不伪造金额。
- 单价只改 `rates.py`。`pricing.py` 只放公式；`engines/backend_bridge/model_billing` 只借用高峰规则，不在那里另放一套单价。
- `usage_id` 必须同时存在于账本与事件流。`event_id` 唯一，用来保证重复入账不翻倍。
- 计费归属只读显式 `billing_provider` 与 `model_config_id`：`billing_provider` MUST 由来源 API 协议 `credential_type` 派生并归一为 `deepseek` / `dashscope` / `openai` / `other`，显式值（含 `other`）入库前 MUST NOT 再被模型名启发式改写。MUST NOT 从 `api_key_env` 前缀或模型配置的展示 `provider` 推断厂商；`api_key_env` 只作密钥引用与排障标签。`model_config_id` 是可空 `SET_NULL` 外键，历史行保持 `NULL` 且不重写旧 `provider` / `model` / 费用。缺显式归属的旧/外部事件只可按模型名兜底并写 `metadata.attribution_source="model_name_fallback"`，不得读取 `api_key_env`。批量入账逐行隔离异常，单行写入失败只记日志并继续后续合法行。
