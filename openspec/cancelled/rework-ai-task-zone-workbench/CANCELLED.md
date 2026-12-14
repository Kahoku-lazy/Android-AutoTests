# 已取消：rework-ai-task-zone-workbench

> 状态：**cancelled**（2026-12-14，需求方决定：放弃不做）
> 原因：**范围与已落地的实现冲突且没有开工**（tasks 0/18，2026-12-10 起停）。四页工作台统一骨架中的报告页与任务清单部分，已被 2026-12-11 的归档变更按另一套口径交付；继续按原 proposal 施工会与现状互相覆盖。
> 位置：`openspec/cancelled/rework-ai-task-zone-workbench/`（不在 `openspec/changes/` 下，CLI 不会列为活跃变更）

## 取消前的原定内容（摘自 proposal）

把侧栏「AI任务」组四页（任务清单 / 用例管理 / BUG 单 / 测试报告）收成同一套工作台骨架：页头 → 状态条（新增共享件 `StatStrip`）→ 工具条 → 数据区 → 底栏分页；任务清单 13 列砍到 8 列（附件/耗时/费用移出列表）、BUG 概览并条、报告页三卡改状态条。

## 为什么不再继续

- **报告页**：页头、KPI 六卡、指标口径与页签顺序已由 `2026-12-11-rework-report-page-chrome`、`2026-12-11-refine-report-viewer-metrics` 落地；台账列集合与删除能力由 `remove-report-outcome-column`、`split-report-identity-columns`、`report-cleanup-and-batch-delete` 落地。本变更的「三张统计卡改为状态条」与现状不同。
- **任务清单**：行列口径已被 `2026-12-11-task-row-result-and-orchestration-tag` 与 `2026-12-14` 的费用列调整改写；本变更「附件/耗时/费用移出列表」与现状（费用保留在列表内）方向相反。
- **BUG 单 / 用例管理**：本变更要求表头去图标、控件收进 `⋯`、页头合并新建与搜索；这些与当前页面一致度需要重核，不能直接按 2026-12-10 的设计施工。
- 0/18 任务从未开工，工作台骨架与 `StatStrip` 共享件都不存在。

## 恢复方法

把本目录整体移回 `openspec/changes/rework-ai-task-zone-workbench/`，它会重新出现在 `openspec list`，tasks 仍是未勾选状态。

恢复前**必须**先按当前页面重写 proposal 与 specs 的列集合、统计形态与页头口径，否则会与上面列出的六个归档变更冲突。

## 取消后的实际影响

只去掉跟踪载体，不改代码：四页当前的工作台形态保持现状。若后续仍要做统一骨架，建议按页面拆成独立变更（一次一页），避免四页绑定在一个大单里。
