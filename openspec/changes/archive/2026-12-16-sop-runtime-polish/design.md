## Context

- 403–405 的 `总耗时 - cost_s` 平均 3.35s，而引入每步新角色前约 1.69s；每步 `build_bound_roles` 都会重新调用 `build_agent_model`、`select_tools`、`_skill_dirs`。
- 点阵结果 `marks` 现为 `{index,nx,ny,row,col}` 对象数组；3×3/5×5/7×7 分别约 681/1454/2727 字符（不含图片）。
- tap 逐条耗时显示：`with_screen` 未开启的 tap 稳定 31–36ms；317–500ms 全部出现在 `with_screen=true` 的 tap 上，属于动作后等待新帧/稳定窗口/JPEG 编码的预期成本，不是控制通道回退。独立实测 `session.tap` 为 31ms，控制 socket 正常。

## Goals / Non-Goals

**Goals:**

- 同一次 SOP 运行内只构造一次模型客户端，并复用工具定义与技能解析结果，同时保持每步 Agent 上下文隔离。
- 点阵元信息文本减半，保留所有选点必需信息，同步技能读取说明与已确认的 3×3/5×5 规则。
- 用例步骤拆分为更小的可独立验收节点。

**Non-Goals:**

- 不改 tap 控制通道（排查已排除回退）；不调 `SETTLE_WINDOW_S` 或截断动作后截图等待。
- 不改 Agentscope 库，不引入跨任务缓存。
- 不改数据库提示词；不改变工具名、图片块位置与 7×7 工具参数支持（仅技能不再引导）。

## Decisions

**D1 运行内缓存放在 `bound_roles` 的可选 `cache` 参数。**

`build_bound_agent`/`build_bound_roles` 增加可选 `cache: dict | None`。缓存键分别基于 `id(RoleBinding)` 与 `(skills, include_admin_skills)`、`(id(binding), readonly, kind)`；`bound_sop` 在运行开始时创建 `cache = {}`，初始角色和 `_step_roles` 工厂共用。模型、工具与技能目录的复用只发生在同一次运行；观测中间件、Agent 与对话历史不入缓存。调用方不传 `cache` 时完全沿用旧路径。`id(binding)` 仅用于本次运行内对象身份，绑定对象在运行期存活且不跨任务，避免模型/工具跨任务泄漏。

**D2 点阵 `marks` 改为四元组数组。**

`_grid_records` 产出的每项改为 `[row, col, nx, ny]`（无行列时不追加 row/col，保留 `[nx, ny]`），`grid` 元数据、标记绘制与图片不变。工具函数 docstring 的 Returns 说明改为四元组；`ui-execution` 技能同步说明按行列读取第 3、4 项。

**D3 技能规则按已确认结论收敛。**

`ui-execution` 定位档位改为：常规 3×3，小目标/小图标用 5×5；不推荐 7×7，5×5 不贴合时缩小步长复核。动作后优先使用 `with_screen=true` 直接确认，避免额外截图轮次。该文件是工作区即时加载的技能正文，无需改数据库提示词。

**D4 用例拆分只改数据。**

H705F DIY 用例第 3 步拆成两步，通过 `case_manager.api.update_row` 更新，不新增步骤格式、不改发布版本。

## 模块防火墙自检

- `backend_bridge` 只改装配层，不 import app/django；`ae_harness` 只改工具返回格式，不反向依赖平台。
- 缓存只在 `bound_sop` 调用栈内存在，模块级不保存；不引入新异常类、不改钱与配额口径。
- 测试：临时验证放 `temps/`，并运行既有契约、集成与 `python -m run check`。

## Risks / Trade-offs

- [共享模型对象可能被 Agent 修改] → 经代码检查 Agent 只持有并调用模型；以一次真实三步任务验证上下文隔离、token 与结果正常；如发现状态互串则回退为仅缓存工具/技能并重新评估。
- [共享 FunctionTool 对象可能被 Toolkit 修改] → 以真实任务与工具调用验证；无缓存路径保持原样。
- [四元组格式与旧提示词/技能不匹配] → 同步更新技能正文并在真实任务中观察模型正确读取；提示词正文未引用 marks 字段名。
