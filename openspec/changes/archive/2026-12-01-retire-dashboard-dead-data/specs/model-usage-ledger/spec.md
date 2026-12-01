## REMOVED Requirements

### Requirement: Voice 用量图表

**Reason**: Voice 链路已随 `voice-workflow-exit` 下线，`source=voice` 不再有任何写入方；图表、切换控件与 `voice_by_model` 聚合都在渲染空数据，且 `api_tokens` 的 Voice 分线每次请求要多打一条 SQL。

**Migration**: 删除前端「Voice 来源 Token 消耗」图表与「Voice」切换；若未来重新引入语音来源，按新来源重新立项，并只用 `source` 维度聚合，不再恢复本文的 `LLM/TTS/Realtime/Embedding/ASR` 分类图。

### Requirement: 用量来源过滤

**Reason**: 该要求只为仪表盘 `usage_ledger.voice_today / voice_total` 提供 `source` 过滤能力；`usage_ledger` 字段与 `usage_summary()` 一并删除后，能力没有消费者。

**Migration**: 需要按来源汇总时，在 `usage_ledger.api` 新建单一聚合入口并带真实消费者；`ai_usage_records.source` 列与索引保留，不做数据迁移。
