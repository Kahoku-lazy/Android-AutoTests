## Why

任务清单里每个任务都有创建人，但 BUG 单只有 `created_by`（用户 ID 快照），列表不展示，也无法按人统计。运营排查时经常要问「这批 BUG 是谁的任务挂的」，现在只能逐条打开详情再回头看任务。

## What Changes

- BUG 列表新增「创建人」列：后端用 `backend.shared.users.usernames_by_id` 把 `created_by` 解析成用户名，新增 `created_by_name` 字段。
- 列表接口新增 `owners`：按当前筛选条件统计每个创建人的 BUG 数量。
- 分布区右侧新增「BUG 归属」柱状图（第三个面板），展示 `owners`；两张饼图相应左移并略缩小半径以容纳三栏。
- 分布区顶部改为三列标题行：`BUG 分布` / `任务分类` / `BUG 归属`，分别对齐下方三块图。
- 表格去掉 Element Plus `.cell` 的默认左右内距，避免与 flat 皮肤的表头/单元格 padding 叠加造成表头截断，同时给新增列腾出宽度。

## 关联文档

无 PRD 需求编号：本变更为运营统计与列表信息补全，`.openspec.yaml` 置 `skip_specs: true`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- 后端：`bug_manager/api.py`（用户名解析、`owners` 统计、`created_by_name` 序列化）。
- 前端：`types.ts`、`constants.ts`（新增列与宽度重排）、`useBugList.ts`（owners）、`index.vue`（创建人列）、`helpers/bugDistribution.ts`（柱状图 + 标题）、`BugDistributionChart.vue`、`echarts-setup.ts`（注册 `TitleComponent`）。
- 不改：BUG 分类与状态的判定、任务侧任何字段。
