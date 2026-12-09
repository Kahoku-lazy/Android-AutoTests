## REMOVED Requirements

### Requirement: 评测语义只在引擎层实现

**Reason**: `engines/eval` 与 `engines/backend_bridge/eval` 一并删除，引擎侧不再承载评测语义。

**Migration**: 无替代；平台不再提供评测能力。

### Requirement: 裁判模型由调用方指定

**Reason**: 不再有 LLM 裁判调用。

**Migration**: 无替代。

### Requirement: 评测方法可枚举且带判定点

**Reason**: 评测方法枚举随引擎包删除。

**Migration**: 无替代。

### Requirement: 一次运行产出一份官方看板与结构化结果

**Reason**: 看板与结构化结果的产出链路删除，`deepeval` 依赖同时移除。

**Migration**: 无替代；历史看板不保留。
