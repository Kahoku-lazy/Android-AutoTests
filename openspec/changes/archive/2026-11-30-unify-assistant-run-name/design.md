## 目标

让「同一张名片在对话与 SOP 两条链路里只有一个运行名」，同时保住「能追到哪条 Agent 配置」这条排查能力。

## 设计

- `_snapshot_for(card)`：`name` 取 `card.display_name`，新增 `role_name` 取 `AIRole.name`。快照仍是「首次发送冻结」，历史栏不回填。
- `_reply()` 里 `role = agent.name` 保持不动（此时已等于显示名）；`AgentEventRecorder(..., role_models={role: model_name})` 的键仍是实际 Agent 名，记账与报告一致。
- `_dump_meta`：新增 `"role_name": str(snapshot.get("role_name") or "")`，报告元数据与 raw dump 都能读到配置名。
- `align_run_names` 的同名后缀逻辑只作用于工作流两侧，对话侧不参与，避免把后缀带到单人对话。

## 为什么不是反过来（统一到 role.name）

工作流版本里的 `run_name` 已经按规格取「名片显示名」，且发布快照被工作流任务读取；改它等于改版本语义与历史报告。把对话侧对齐过去成本更低、破坏面更小。

## 风险与回退

| 风险 | 影响 | 回退 |
|---|---|---|
| 新对话栏报告角色名变化 | 仅影响新建对话栏，历史栏冻结不变 | `_snapshot_for` 的 `name` 改回 `role.name` |
| 集成用例按旧名断言 | 需同步改断言 | 同左 |

## 验证

- 集成：`tests/ai_assistant/integration/test_turn_report_artifacts.py` 断言报告角色名为名片名、元数据含配置名。
- 回归：`test_turn_loop.py` 不依赖名字，跑通即可；`python -m run check`。
