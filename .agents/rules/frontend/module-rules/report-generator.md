# report-generator

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本模块只有 `/reports`。不恢复 `/reports/:runId`、`/reports/{run}/{name}`、`/reports/cases/:type`，也不恢复已退役的 `agent-reports` 模块。
- 打开报告按行的 `view_kind` 分流：`document` 行在本页内以 `run`、`name` 查询参数打开覆盖层视图；`legacy_html` 行复用既有通道——SOP 用 `task-list/api/tasks.ts` 的 `fetchTaskReport`，智能体用 `ai-assistant/api/assistants.ts` 的 `issueLogTicket` 与 `threadLogUrl`。
- 报告正文按文档接口分段读取（`meta` / `report` / `trace` / `events` / `raw`），截图走媒体接口；本模块不拼磁盘路径，也不内联 base64。
- 不直打 `/api/tasks/*` 或 `/api/ai/*` 的任务接口。
- KPI 与筛选计数用接口返回的 `summary`。不在前端把行再加一遍。
- 本模块只读。不写业务数据，不恢复通过率趋势、任务卡列表，也不恢复 csv / md 下载。
