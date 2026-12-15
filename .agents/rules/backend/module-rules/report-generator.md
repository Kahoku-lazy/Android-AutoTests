# report-generator

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 只读。可以读 `task_list.Task`、`ai_assistant` 的三张 Model 和 `task_list.case_identity`，不写任何业务表。
- 不 import `dashboard`、`ai_assistant`、`task_list` 的 service、views 或 runner。
- 不扫磁盘发现报告。SOP 归档正文走 `GET /api/reports/{run}/{name}/file/`，智能体正文走对话栏日志 ticket。本 App 的现行读口是 `GET /api/reports/`、`GET /api/reports/{run}/{name}/document/`、`GET /api/reports/{run}/{name}/file/` 与 `GET /api/reports/{run}/{name}/media/{key}/`。旧 `/api/ai/agent-reports/` 已下线，不恢复。
- `/api/reports/cases/`、`/api/reports/run/{run_id}/`、`/api/reports/{filename}*` 保持 404。旧 csv/md 端点、`rg_reports`、`rg_report_templates`、`ReportGenerator`、`save_report` 已退役，不恢复。
- 每来源扫描不超过 1000 行，合并返回不超过 500 行。不联表读智能体大字段。
