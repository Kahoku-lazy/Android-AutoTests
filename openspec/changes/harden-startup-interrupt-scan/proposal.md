## Why

`AiAssistantConfig.ready()` 在每次进程启动时调用 `mark_interrupted_running()`，把 `ai_assistant_threads` 里**全部** `running` 改成 `interrupted`。

当前部署是单进程 daphne，这条等价于「重启前的轮次作废」，是对的。但它把「进程生命周期」当成了「全局真理」：一旦上多 worker（或滚动重启、或 `python -m run restart` 时新旧进程短暂共存），**新起来的进程会立刻把另一个进程正在跑的轮次判死**——用户看到「已中断」，而实际上那一轮还在跑，最后还会写回一条消息，状态与内容自相矛盾。

这类问题不会在单机测试里出现，属于「上线拓扑一变就爆」的隐性债，应该在多 worker 之前先改成可判定的事实。

## What Changes

- `ai_assistant_threads` 增加两个字段：`owner_instance`（实例标识，启动时生成）与 `heartbeat_at`（最近心跳时间）。
- 轮次运行时按固定间隔刷新自己的 `heartbeat_at`（复用任务侧 15 秒心跳的同一手法，不引入新依赖）。
- 启动扫描改为「只把心跳超时（或从未有心跳且 `updated_at` 已超过阈值）的 `running` 标为 `interrupted`」；其他实例的正常轮次 MUST 不动。
- 扫描函数保留可重复调用（启动一次 + 未来可挂到清理任务），MUST 幂等。
- 单进程部署下行为与现状等价：重启后旧心跳不再更新，达到阈值即被标记。

**新增**：一条迁移（两个可空字段 + 索引）、一个实例标识常量；**不新增**异常类、端点、外部依赖。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`：「重启后不续跑」的判定从「进程启动即全量作废」改为「按实例心跳超时判定，不误杀其他实例」。

### New Capabilities

（无）

## Impact

- **代码**：`backend/apps/ai_assistant/models.py`、`services/assistant_threads.py`（心跳 + 扫描）、`api.py`、`apps.py`
- **迁移**：`ai_assistant/migrations/`（新增两列 + 索引），需 `makemigrations --check`
- **测试**：`tests/ai_assistant/api/test_assistant_threads.py`（不误杀 / 超时标记 / 幂等）
- **部署**：`python -m run restart` 的停机排空语义不变；多 worker 前需确认每个进程各自生成实例标识
- **文档**：模块文档「对话与快照」补心跳口径
