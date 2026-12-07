## Why

BUG 页的分类筛选是一排页签，选项多了以后横向占位且与状态筛选视觉重复；同时分布图取的是**全局汇总**，切筛选后图表不动，用户会以为筛选没生效。另外后端已支持「需求拆解」分类（`BugTicket.CATEGORY_REQUIREMENT_BREAKDOWN`），但筛选、图例、柱状条都没有它，这类 BUG 在页面上找不到入口。

## What Changes

- 分类筛选由页签改为下拉（`ControlSelect`），选项补齐「需求拆解」。
- 列表接口新增 `distribution`（**按当前筛选条件统计**）；`summary` 保持全局，供顶部 KPI 卡片使用。
- 分布图改用 `distribution`：切换分类/状态/关键词后，饼图与柱状条同步更新。
- 分布区改为**左右一分为二**：左侧「处理状态」饼图、右侧「任务类型」饼图（原柱状条取消），两张饼图同步放大。
- 两张饼图都过滤掉值为 0 的扇区，避免出现 `0%` 的假扇区。
- 分类标签与类型定义补 `requirement_breakdown`。

## 关联文档

无 PRD 需求编号：本变更为列表可用性与统计口径修正，`.openspec.yaml` 置 `skip_specs: true`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- 后端：`bug_manager/api.py` 的 `list_bugs` 多返回一个 `distribution`。
- 前端：`constants.ts`（分类选项/标签）、`types.ts`（分类联合类型与汇总字段）、`useBugList.ts`、`index.vue`（下拉 + 传 distribution）、`BugDistributionChart.vue`、`helpers/bugDistribution.ts`。
- 不改：BUG 状态口径、任务侧、批量操作与关联任务跳转。
