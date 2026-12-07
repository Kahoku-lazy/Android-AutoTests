## 1. 后端

- [x] 1.1 `list_bugs` 增加 `distribution`（按筛选后的 qs 统计），`summary` 保持全局。
- [x] 1.2 新增 `tests/bug_ticket/api/test_bug_tickets.py` 对 `distribution` 的断言（随分类筛选变化）。

## 2. 前端

- [x] 2.1 `types.ts`：`BugCategory` 补 `requirement_breakdown`；`BugSummary` 补该字段；`BugListData` 补 `distribution`。
- [x] 2.2 `constants.ts`：`BUG_CATEGORY_TABS` 改为 `BUG_CATEGORY_OPTIONS`（含需求拆解），`BUG_CATEGORY_LABELS` 补项。
- [x] 2.3 `helpers/bugDistribution.ts`：取消柱状条，改为左右两张饼图（状态 / 任务类型），两图都只送 `value > 0` 的扇区，共用白缝+投影+外标签模板。
- [x] 2.4 `BugDistributionChart.vue`：图表高度 260 → 320。
- [x] 2.5 `useBugList.ts`：保存并暴露 `distribution`。
- [x] 2.6 `index.vue`：分类页签换成 `ControlSelect`；`BugDistributionChart` 改收 `distribution`。
- [x] 2.7 清理 `index.style.css` 里失效的 `.bug-category-tabs` 规则。

## 3. 验证

- [x] 3.1 `pytest tests/bug_ticket`、`ruff check`、`ruff format --check` 通过。
- [x] 3.2 `typecheck`、`lint:styles`、`vitest tests/bug-manager` 通过。
- [x] 3.3 浏览器实测：`?category=requirement_breakdown` 时 `summary.total=101`、`distribution.total=3`，两张饼图随筛选变化，任务类型饼图显示「需求拆解 2.97%」。
