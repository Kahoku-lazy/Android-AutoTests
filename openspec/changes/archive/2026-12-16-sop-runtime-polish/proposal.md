## Why

`sop-round-context` 落地后，403–405 三次任务已全部完成，但仍有可回收的固定开销与文本冗余：每步新角色都会重新构造模型客户端、工具对象并扫描技能目录，使 `总耗时 - cost_s` 从约 1.69s 升到 3.35s；点阵结果的 `marks` 仍以每点 5 个键的完整对象返回，5×5 时单次元信息约 1.45KB。tap 的 317–500ms 耗时经本轮排查确认并非 scrcpy 控制通道回退，而是模型在 `with_screen=true` 时主动带出的动作后截图等待与编码成本，快速路径仍稳定在 31–36ms，因此本变更不做 tap 通道改造。

## What Changes

- 平台 SOP 同一次运行内复用模型客户端、已选定的工具定义与已解析的技能目录；每步仍新建独立 Agent 与对话上下文，缓存只存在于本次运行装配内。
- `adb_screenshot_grid` 的 `marks` 改为按行优先的紧凑四元组 `[row, col, nx, ny]`，保留 `grid` 元数据、`screen`、新鲜度字段、耗时、时间戳与图片块；图片上的点阵标注不变，同步更新 `ui-execution` 技能读取方式与已确认的点阵档位规则。
- 更新 `ui-execution` 技能：默认 3×3、小目标 5×5（必要时减小步长），不再以 7×7 作为最高档；动作后可利用 `with_screen=true` 直接确认结果。
- 用例侧配合：把 H705F DIY 用例中“新建并保存命名 DIY 灯效”拆为“打开编辑页并命名”和“保存并确认列表出现”两步，缩短单步轮次；此项为数据调整，不进入代码规格。

## 关联文档

关联任务结论：403–405 报告与 384–405 点阵使用统计（3×3 55.6%、5×5 39.5%、7×7 4.9%，无坐标误差型验收驳回）。无对应 PRD 文档。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- `backend-bridge-sop`: 每步角色复用运行内模型、工具与技能解析结果。
- `ai-device-action`: 点阵候选点改为紧凑四元组格式。

## Impact

- 代码：`engines/backend_bridge/workflow/bound_roles.py`（可选缓存）、`engines/backend_bridge/workflow/bound_sop.py`（同次运行传入缓存）、`engines/ae_harness/tools/adb/tools.py`（`marks` 紧凑格式）、`engines/backend_bridge/skills/platform/ui-execution/SKILL.md`（点阵档位与 marks 读取方式）。
- 数据：更新 H705F DIY 用例 `TC-20261117-0030` 的步骤；不修改已发布工作流提示词。
- 测试：更新/补充临时验证脚本，运行既有契约测试与全部门禁。
