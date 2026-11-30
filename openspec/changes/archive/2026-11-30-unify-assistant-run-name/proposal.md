## Why

同一个助手在两条链路里以两个名字出现在报告与日志中：

- 对话：`_snapshot_for` 把 `name` 设成 `AIRole.name`（运营配置名，如「执行配置」），`thread_agent` 用它建 Agent；
- SOP：发布版本与解析都用名片 `display_name`（如「涂鸦小助手」）作 `run_name`。

运营在报告里找「小助」的对话记录，看到的是「执行配置」；同一张名片的两类产物在报告台账里也对不上号。名字不是行为，但它是排查的入口，应该只有一个。

## What Changes

- 对话快照的 `name` 改为名片 `display_name`，与工作流 `run_name` 同源；`role_name` 作为独立字段保留在快照里，只用于元数据与排查。
- `_dump_meta` 增加 `role_name` 输出，报告元数据仍能追到是哪条 Agent 配置。
- 已有对话栏的 `snapshot` 是冻结的，MUST NOT 回填改写；只有新建对话栏使用新命名。
- 报告与日志的角色标签随之统一；`role_models` 映射的键仍取实际 Agent 名，保持记账不受影响。

**不新增**：数据库字段（`snapshot` 是 JSON）、迁移、端点。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`：新增「对话里的运行名与工作流同源（名片显示名）」。

### New Capabilities

（无）

## Impact

- **代码**：`backend/apps/ai_assistant/services/assistant_threads.py`（`_snapshot_for`、`_dump_meta`）
- **测试**：`tests/ai_assistant/integration/test_turn_report_artifacts.py`、`tests/ai_assistant/integration/test_turn_loop.py`（按新名断言）
- **文案/报告**：新建对话栏的报告角色名由「配置名」变为「名片名」；历史对话栏不变
- **文档**：模块文档「对话与快照」节补一句
