## REMOVED Requirements

### Requirement: 评测只产评分，不阻断发布

**Reason**: 平台助手评测整体退役，评分不再产出，发布链路本来就只校验草稿与编辑权。

**Migration**: 无替代能力；发布行为见 `assistant-eval` 的「发布只校验草稿与编辑权」。

### Requirement: 两项评分指标与判分口径

**Reason**: 评测能力退役，提示词与交接文本两项打分口径不再保留。

**Migration**: 无替代；历史评分在 `temps/eval_tables_backup_2026-12-09.json` 留档。

### Requirement: 评分必须落库并可对比历史

**Reason**: 5 张 `ai_eval_*` 表随能力下线删除。

**Migration**: 历史数据留档于 `temps/eval_tables_backup_2026-12-09.json`，不再提供页面与接口查询。

### Requirement: 交接文本取自已归档运行产物

**Reason**: 评分入口删除后不再有读取交接文本的调用方。

**Migration**: 无替代；运行产物中的交接文本仍按原方式归档。

### Requirement: 判分用量按次入账

**Reason**: 不再有 LLM 裁判调用，也就不再有判分用量入账。

**Migration**: 无替代；用量账本 `usage_ledger` 的其他入账口径不变。

### Requirement: 真题集评分

**Reason**: 评测题 → 编译 SOP → 真机跑 → 裁判评分的闭环整体退役。

**Migration**: 无替代；题库数据留档同上。

### Requirement: 页面展示评分与历史对比

**Reason**: `/ai-assistant/evals` 与 `/ai-assistant/eval-cases` 两个页面删除。

**Migration**: 无替代。
