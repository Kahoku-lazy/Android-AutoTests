## 决策

**D1：创建人展示用 `created_by_name`，不直接显示 `created_by`。**
`created_by` 存的是任务创建者（`Task.created_by`，缺失时回落 `agent.owner_id`），实际是用户 ID。任务清单早就用 `usernames_by_id` 解析成用户名再展示；BUG 列表沿用同一口径，避免出现「创建人 = 1」。

**D2：「BUG 归属」只做柱状图，不再加一张饼图。**
两饼一柱已经是三栏，再加饼会挤压标签；归因是人名（类目多、名字长），柱状图天然适合按人比较。

**D3：`owners` 跟随筛选条件。**
与 `distribution` 同源（都基于筛选后的 qs），这样切分类/状态/关键词时三块图讲的是同一批数据；顶部 KPI 仍是全局口径。

**D4：去掉 `.cell` 的 12px 默认内距（仅 flat 皮肤）。**
flat 皮肤给 th/td 设了 12px padding，Element Plus 的 `.cell` 又有一层 12px，实际每格左右各 24px，导致新增「创建人」列后表头被截断。去掉 `.cell` 内距后每列多出 24px 可用宽度，表头与标题都不再省略。

**D5：标题放在 HTML 三列网格里，不用 ECharts `title` 组件。**
三块图在同一张 canvas 上，用 ECharts `title` 只能各自绝对定位，和下方图形的圆心容易错位；改成一个 3 等分网格的 HTML 标题行，`任务分类` / `BUG 归属` 居中，天然与 17% / 50% / 84% 的面板中心对齐，也省掉了 `TitleComponent` 的注册。

## 风险

| 风险 | 处置 |
| --- | --- |
| 用户名解析 N+1 | 列表一次性 `usernames_by_id([...])`；详情/更新单条解析 |
| `created_by` 为空或非数字 | `usernames_by_id` 只查数字 ID，失败回落原值，最终展示「未知」 |
| 三栏在小屏挤压 | 图表面板按百分比定位，窄屏下仍会等比缩小；表格本身已有横向滚动兜底 |

## 验证

- `pytest tests/bug_ticket`（含 `owners` 随筛选变化、空集合为 `[]`）。
- `typecheck` / `lint:styles` / `vitest tests/bug-manager`。
- 页面：`创建人` 列显示 admin / kahoku；右栏「BUG 归属」柱状图 admin 92、kahoku 7、verify 2；表头无截断、标题无省略。
