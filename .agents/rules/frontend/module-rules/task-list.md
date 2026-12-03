# task-list

改这个模块时会碰到别的模块，代码里看不出的边界：

- `/tasks` 是创建任务的唯一入口。不在 `ai-assistant` 的卡片上加任务按钮、任务链接或任务弹窗。
- 任务没有详情页。不恢复 `/tasks/:id`，也不恢复 `GET /api/tasks/{id}/report/`。恢复任一项要先走 OpenSpec。
- 工作流候选只走 `GET /api/tasks/workflow-options/`。不在本模块直接调 `/api/ai/sop-workflows/`。
- 用例候选走 `/api/cases/projects/automation/`，这是登记过的跨模块读取。除此以外，任务接口仍走 `/api/tasks/*`，不直打 `/api/reports/task/*` 或 `/api/ai/agent-tasks/*`。
- 打开报告走 `fetchTaskReport`，地址是 `/api/ai/agent-reports/<run>/<name>/`。这是报告读取的唯一下口，不在其他模块另拼。`bug-manager` 与 `report-generator` 都复用这个导出。
- `release_version` 只展示：`sop` 显示 `vN`，`goal` / `team` 显示「最新」。不在前端重算版本或费用。
