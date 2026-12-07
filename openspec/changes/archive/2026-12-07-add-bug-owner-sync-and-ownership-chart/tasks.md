## 1. 后端

- [x] 1.1 `serialize_bug` 增加 `created_by_name`；详情/更新路径用 `_owner_name` 解析。
- [x] 1.2 `list_bugs` 批量解析创建人用户名，并新增 `owners` 统计（跟随筛选）。
- [x] 1.3 `tests/bug_ticket/api/test_bug_tickets.py`：断言 `owners` 全量统计与筛选后为空。

## 2. 前端

- [x] 2.1 `types.ts`：新增 `BugOwner`、`created_by_name`、`owners`。
- [x] 2.2 `constants.ts`：新增「创建人」列（`created_by_name`），并按列重排最小宽度。
- [x] 2.3 `useBugList.ts`：保存并暴露 `owners`。
- [x] 2.4 `index.vue`：渲染创建人列，`owners` 传给图表。
- [x] 2.5 `helpers/bugDistribution.ts`：新增「BUG 归属」柱状图，两饼左移、半径 58%。
- [x] 2.6 `index.vue` + `index.style.css`：顶部三列标题行（BUG 分布 / 任务分类 / BUG 归属），取消 ECharts 内建标题。
- [x] 2.7 `workbench-theme.css`：flat 皮肤去掉 `.cell` 默认内距，解决表头截断。

## 3. 验证

- [x] 3.1 `pytest tests/bug_ticket`（11 通过）、`ruff check` / `ruff format --check` 通过。
- [x] 3.2 `typecheck`、`lint:styles`、`prettier`、`vitest tests/bug-manager`（24 通过）。
- [x] 3.3 浏览器实测：三栏图表与创建人列；表头 `scrollWidth === clientWidth`，标题无省略。
