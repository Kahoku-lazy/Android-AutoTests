# 已取消：report-document-rendering

> 状态：**cancelled**（2026-12-14，需求方决定：「承认独立路由」后一并处理该变更）
> 原因：**已被后续变更取代且口径相左**（tasks 16/34，自 2026-12-07 起停在原处）。它建立的报告文档、文档 / 媒体 / 事件接口与平台内查看页都已落地，且页面口径被之后六个归档变更改写；它剩余的 delta 与现行主规格相反，无法归档。
> 位置：`openspec/cancelled/report-document-rendering/`（不在 `openspec/changes/` 下，CLI 不会列为活跃变更）

## 取消前的原定内容（摘自 proposal）

把 Python 拼字符串产出的 30–135 MB 单文件 HTML 报告，改成「引擎产出 `agent-report/1` 文档 + 平台 Vue 渲染」：新增报告文档、报告媒体、事件分页三个接口；`GET /api/reports/` 每行增 `view_kind`；平台内报告查看页 `/reports/:run/:name`；旧 HTML 只读归档。

## 为什么不再继续

它的 delta 写的是**立项时的口径**，与现行主规格已经相反：

| 该变更的 delta | 现行主规格 / 代码 |
| --- | --- |
| `报告在平台内按五页签渲染`（报告/概览/阶段/事件流/原始记录） | 三个页签「概览 / 截图 / 报告」 |
| `REMOVED 报告工作台单路由约束` + `ADDED 报告工作台两路由约束` | 主规格已经是「列表 `/reports` + 查看页 `/reports/{run}/{name}`」两路由，再归档会与主规格重名、REMOVE 找不到目标 |
| 台账六列、结果摘要、身份列等初版口径 | 已由 2026-12-10 ~ 12-11 的四个台账变更改写 |

未勾的 18 项任务，其对应的页面、接口与交互已在下列归档变更里按新口径交付：

- `2026-12-10-remove-report-outcome-column`、`2026-12-10-split-report-identity-columns`（台账列）
- `2026-12-11-rework-report-page-chrome`、`2026-12-11-rework-report-frame-grid`（页头、KPI、截图墙）
- `2026-12-11-refine-report-viewer-metrics`（页签顺序、耗时、词元）
- `2026-12-11-report-cleanup-and-batch-delete`（删除 / 清空）
- 本次 `report-verdict-and-step-attempts`（结论同源、尝试分块、台账结论列）

即：能力已经存在，缺的只是这个变更单自身的收尾。继续维护它的成本高于价值，且归档会污染主规格。

## 恢复方法

把本目录整体移回 `openspec/changes/report-document-rendering/`，它会重新出现在 `openspec list`，tasks 仍是未勾选状态。

恢复前**必须**先按现行主规格重写 `specs/` 下全部 delta（尤其 `report-document-viewer` 与 `report-ai-task-list`），否则归档会把五页签与单路由口径写回主规格。恢复前也建议先复核 proposal 的事实是否仍成立——代码已经动了一轮。

## 取消后的实际影响

只去掉**跟踪载体**，不改代码：报告查看器、文档 / 媒体 / 事件接口、台账与旧 HTML 归档都在正常运行。
