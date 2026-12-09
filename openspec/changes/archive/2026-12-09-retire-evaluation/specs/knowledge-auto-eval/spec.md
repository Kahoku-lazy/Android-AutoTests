## REMOVED Requirements

### Requirement: 合成评测集生成

**Reason**: 知识库自动评测整体退役，不再生成合成评测集。

**Migration**: 无替代；历史评测数据留档于 `temps/eval_tables_backup_2026-12-09.json`。

### Requirement: 指标评分与报告口径

**Reason**: `eval_metrics.py` 与报告口径随能力删除。

**Migration**: 无替代。

### Requirement: 评测运行生命周期与权限

**Reason**: `/api/knowledge-search/evaluations/` 两条端点下线，`KsEvalRun` 表删除。

**Migration**: 无替代。

### Requirement: 评测用量逐调用入账

**Reason**: 评测调用不再发生，不再有对应入账。

**Migration**: 无替代；检索链路的用量口径不变。

### Requirement: 前端评测区

**Reason**: 知识页评测区（`EvalPanel` / `EvalReport` / `EvalTriggerDialog`）删除。

**Migration**: 无替代；检索配置区（`RetrievalSettingsDialog`）保留。
