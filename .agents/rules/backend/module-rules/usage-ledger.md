# usage-ledger

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 只写 `ai_usage_records`。不修改任务、语音或其他业务表。
- 任务与语音入账失败只记日志，不影响任务终态或语音会话。
- 价目未收录时 token 照记，费用写 0。不伪造金额。
- 单价只改 `rates.py`。`pricing.py` 只放公式；`engines/backend_bridge/model_billing` 只借用高峰规则，不在那里另放一套单价。
- `usage_id` 必须同时存在于账本与事件流。`event_id` 唯一，用来保证重复入账不翻倍。
