## Why

删掉「结果摘要」列后，台账只剩一列承载身份：它把两类来源的信息叠成两行——SOP 行是「用例名 / 工作流名」，智能体行是「助手名 / 助手编号」，同一列里主次顺序还相反。视觉上这一列又是唯一带 `min-width` 的列，独占全部剩余宽度，于是右侧出现大片留白（见截图红框）。

同时，行点击与「查看报告」按钮是两条并行的跳转入口：想选中一行里的编号复制、或只是点空白处，都会误触打开报告。

## What Changes

- **拆列**：原「用例 / 助手」拆成「AI助手」与「用例」两列。
  - `AI助手`：SOP 行取工作流名称（`task_title`），智能体行取助手名称（`assistant_name`，缺失回退助手编号）。
  - `用例`：SOP 行取用例名称（`case_label`），没有用例名称时显示任务 ID（`#task_id`）；智能体行没有用例，显示助手编号（如 `20261116_8PD`）。
- **列宽分摊**：除操作列固定 132px 外，其余五列都改为 `minWidth`，剩余宽度按比例分摊到每列，不再由单列独占。
- **单一跳转入口**：移除 `@row-click` 与行级 `cursor: pointer`（`ac-table-wrap--clickable`），只有「查看报告」按钮打开报告；按钮保留 `@click.stop`。
- **不改接口**：`GET /api/reports/` 的 `items` 字段不变，本次只改展示与跳转入口。

## Capabilities

### Modified Capabilities

- `report-ai-task-list`: 台账改为六列（来源、AI助手、用例、关联、生成时间、操作）；只有「查看报告」打开报告。

## Impact

| 面 | 影响 |
|---|---|
| 前端 | `report-generator` 的 `constants.ts`、`index.vue`、`index.style.css`、`helpers/report-row.ts` 与两个 P0 用例 |
| 接口 | 无 |
| 数据 | 无 |

## 关联文档

来源：需求方 2026-12-10 截图与说明——列需拆分、留白过多、点击行不应跳转。
