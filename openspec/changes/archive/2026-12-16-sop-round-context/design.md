## Context

当前 `run_sop` 用一个 `SOPStep` 列表把同一对 executor/verifier 实例复用到所有步骤；`bound_sop` 只在运行开始时 `build_bound_roles` 一次。报告与实测显示 executor 上下文随整个任务单调增长（399：6,144 → 57,229 tokens），跨步骤仍携带前一步历史。动作工具（`adb_tap` 等）没有 `with_screen`；结果通过 `_ok`/`_fail` 或 `_screenshot_with_points` 直接产出，缺少统一的耗时与精简层；同一坐标重复操作只在模型自由文本里体现，工具结果没有结构化提示。

## Goals / Non-Goals

**Goals:**

- 平台 SOP 每步使用独立的执行/验收 Agent 实例，共享同一观测中间件、设备锁与运行记录。
- adb 工具结果统一带 `cost_ms`、保留 `timestamp`，去掉冗余字段。
- 动作工具支持 `with_screen` 返回动作后截图；同工具同坐标重复操作在结果中给出警告与坐标列表。

**Non-Goals:**

- 不改数据库提示词、技能名单与工作流发布版本。
- 不改 Agentscope 库；在 `engines/ae_harness/workflow/sop/runner.py` 与 `engines/backend_bridge/workflow/bound_sop.py` 实现角色工厂。
- 不强制模型只走 7×7 点阵或改 `MAX_ITERS`（由提示词/技能版本决定）。
- 不改任务报告格式、工具名、图片块位置。

## Decisions

**D1 角色工厂在 `run_sop` 层实现，按步骤索引调用。**

`run_sop` 新增可选 `step_roles_factory: Callable[[int], Any]`（可返回 awaitable）。第一步复用调用方传入的 `executor`/`verifier`，索引 1 起为每一步调用工厂取得新的一对 Agent；`build_sop` 增加可选 `step_roles` 列表把每步对分别绑到 `SOPStep`。不传工厂时行为与变更前完全一致。`bound_sop` 传一个基于 `build_bound_roles(..., observer=roles.observer)` 的异步工厂，使新实例共享同一观测中间件；`serial_lock` 仍在整个 `run_sop` 外层，重试复用同一步实例由 `SOPStep` 自然保证。

备选：在 `bound_sop` 手写步骤循环——会绕过 `ae_harness` 的 SOPEngine 与事件折叠，否决。

**D2 结果统一包装放在工具装配处，不改每个工具返回结构。**

`build_adb_tools`/`build_adb_readonly_tools` 注册的工具函数统一经 `_instrument` 包装：记录开始时间，调用原函数后给结果 JSON（或 ToolChunk 的文本块）写入 `cost_ms`，删除冗余字段。工具实现函数本身仍可被测试/内部直接调用，签名与 docstring 保持供 FunctionTool 解析。失败结果同样包装，保留 `status=false` 与 `error`。

**D3 动作 `with_screen` 复用既有截图函数。**

四个动作工具新增 `with_screen: bool = False`，成功分支用 `_screenshot_with_points(..., with_timing=True, action=..., extra=动作字段)` 生成带图片块的结果；动作本身仍只执行一次。缺省 false 时走原 `_ok` 路径，保持默认返回结构。

**D4 重复坐标台账用 contextvar 存可变列表，按 lock_serial 重置。**

新增 `engines/ae_harness/tools/adb/ledger.py`，在 `lock_serial` 中调用 `reset_ledger()`；台账只记录 tap/swipe/long_press 的归一化坐标与工具名，最多保留最近 40 条；相同工具+坐标出现第 2 次起返回 `repeat_count`/`warning`/`repeated_actions`。上下文在任务启动时创建列表对象，子协程继承同一引用，故共享记录；任务切换锁定时重置，不影响上一任务。

## 模块防火墙自检

- `engines/ae_harness` 只 import 同包 `ledger`；`backend_bridge` 只 import `engines/ae_harness` 公开/同层模块；不 import Django/apps/device/uart_log/vision。
- 无数据库写库；不改模型、发布版本或用户数据。
- 工具名、入参只新增可选 `with_screen`；不改变已有必需参数顺序。
- 测试：临时验证脚本放 `temps/`（按项目规则不新增 `tests/**/unit`），并运行受影响既有测试与全部门禁。

## Risks / Trade-offs

- [每步实例会重复构造模型客户端，增加装配固定开销] → 先按步骤隔离上下文并观察总耗时；后续可在不改变角色实例的前提下复用同一模型客户端。
- [去掉结果字段可能影响依赖旧字段的提示词/脚本] → 保留 `screen`、`marks`、`fresh/settled/frame_age_ms`、图片块与错误；仅删除 `serial`、`bytes`、`original_bytes`、`media_type`、`image`；并同步规格说明。
- [重复坐标警告可能对不同步骤的合法重复点击误报] → 只作为警告字段，不禁止动作；按工具+坐标精确匹配，任务锁定时重置。
- [包装层覆盖 `cost_ms`] → 统一由包装层测量整次工具调用耗时，保证每次操作都有该字段。
