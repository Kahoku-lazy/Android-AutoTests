## Why

报告查看页现在只能看到「N 次调用 · M 个角色」，看不出这一步的时间花在模型还是工具上；同一页还有四处口径与产品约定不一致（KPI 标签 16px、结论显示后端中文「通过」、Token 显示原始数字、页签顺序与默认页已过时）。取证发现耗时原始数据（`spans[]` 的 `created_at` 差值）已在报告文档里，只是没按子目标聚合、也没回填 `steps[].span_ms`。

## What Changes

- 报告文档 `phases[]` 新增 `model_ms` / `tool_ms`：按本次运行事件流的 `created_at` 差值聚合到子目标；`steps[].span_ms` 缺失（aligned 路径恒为 0）时用同一工具 span 回填。
- 报告页子目标标题行追加「模型时间 / 工具时间」，工具卡显示单次耗时。
- 顶部 KPI 卡片标签字号 20px；第六张卡标签由「Token」改为「词元」，数值按 K/M/B 三档（例：`3.05M`）。
- 结论改为 `PASS` / `FAIL`，后端原文（通过 / 失败 N 次 / 运行中断：…）保留在卡片备注行与概览行。
- 页签顺序改为「概览 / 截图 / 报告」且首屏默认概览；底部工具调用数改用 `meta.summary.tool_calls` 兜底。
- **BREAKING**（仅内部口径）：退役报告页无任何页签入口的「时间轴 + 调用列表」面板（trace 死代码）及对应规格条款；`?part=trace` 接口保持不变。

## 关联文档

（无）：纯界面口径与报告文档字段调整，无 PRD 单号。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`: 页签集合与顺序、首屏默认页、顶部指标卡口径（词元 + K/M/B、标签 20px）、子目标行信息（模型时间 / 工具时间）、结论呈现（PASS/FAIL + 原文）、退役时间轴与调用列表面板、报告文档耗时字段的来源与缺失降级。

## Impact

- 引擎：`engines/ae_harness/event/`（新增 `phase_time.py`，`build_aligned_report` / `build_run_report` 接入）。
- 前端：`modules/report-generator/viewer/**`、`modules/report-generator/types.ts`、新增 `shared/helpers/units.ts` 与 `shared/helpers/duration.ts`、`modules/dashboard/**`（仅 import 路径与测试文件搬迁）。
- API / DB：无接口路径、信封与表结构变化；报告 JSON 新增两个可选字段、一个既有字段开始有值。
- 测试：`frontend/tests/shared/p0`、`frontend/tests/report-generator/p0`、`frontend/tests/dashboard/p0`。
