## Why

2026-12-15 的 H705F DIY 任务报告显示：模型调用已占总耗时 90% 以上，执行角色在一个任务内跨步骤复用同一实例导致上下文从 6K 涨到 57K token，且 5 个成功任务的「新建并保存 DIY 灯效」都因撞到 20 轮上限而重试；同时动作工具无法在同一次调用里带出动作后截图，工具返回还长期携带设备序列号、字节数等决策不需要的元数据，重复点击失败位置也没有结构化提示。

## What Changes

- SOP 运行器支持按步骤新建角色实例：平台 `run_bound_sop` 通过角色工厂为每一步创建新的执行/验收 Agent（共享同一观测中间件与整次运行记录），重试同一步复用该步实例，跨步骤不再继承上一步对话历史。
- 动作工具 `adb_tap`、`adb_swipe`、`adb_long_press`、`adb_press_key` 增加可选 `with_screen` 参数；为真时动作成功后在同一次结果中附带动作后的截图，减少额外截图请求。
- 所有 adb 工具结果统一追加本次调用耗时 `cost_ms`（保留 `timestamp`），并移除 `serial`、`bytes`、`original_bytes`、`media_type`、`image` 等冗余字段；保留图片块、`screen`、`marks`、`fresh/settled/frame_age_ms`、错误信息等决策必需字段。
- 新增任务/会话级动作记录：同一工具对同一归一化坐标重复操作时，工具结果附带重复次数、坐标警告与近期重复动作列表；记录在锁定设备/任务开始时重置。

## 关联文档

无关联 PRD 编号：本变更来自对 H705F DIY 任务报告（任务 384–399）的耗时与重试分析，以及 2026-12-16 的代码与真机行为核查，仓库中无对应 PRD 文档。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- `backend-bridge-sop`: 平台 SOP 每步新建角色实例、按步骤隔离上下文。
- `ai-device-action`: 工具结果带耗时并精简冗余元数据；重复坐标提示；动作可选同返截图。

## Impact

- 代码：`engines/ae_harness/workflow/sop/runner.py`（按步骤角色工厂）、`engines/backend_bridge/workflow/bound_sop.py`（传工厂）、`engines/ae_harness/tools/adb/tools.py`（动作参数、结果包装、重复提示）、`engines/ae_harness/tools/adb/core.py`（重置动作记录）、新增 `engines/ae_harness/tools/adb/ledger.py`。
- 测试：新增/扩充不依赖真机的临时验证脚本（`temps/`），并运行既有 SOP 报告契约、引擎风格与全部本地门禁。
- 不改数据库中的提示词与发布版本；新技能与提示词由运营侧发布后生效。旧任务仍按原发布版本运行。
