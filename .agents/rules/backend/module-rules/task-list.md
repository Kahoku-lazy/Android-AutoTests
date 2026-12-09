# task-list

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 只经 `ai_assistant.api` 取智能体，并只读 `AssistantRelease`。不 import `ai_assistant` 的 views 或 services。`AIAgent`、`filter_agents_for_user`、`resolve_assistant_name` 已不存在，不要恢复引用。
- `ai_assistant` 不得反向依赖本 App。
- 终态之后才调用 `bug_manager.api.record_task_bugs`。台账登记失败只记日志，不得改变任务终态。
- 不提供任务报告端点。报告读取走 `report_generator` 台账与 `ai_assistant` 的报告通道。
- `dashboard` 与 `report_generator` 可以只读本 App 的 Model 和 `case_identity`。不得让它们 import 本 App 的 views、runner 或 service。
- `event_store.py`、`TaskEventSink`、`deepseek_billing.py` 不存在，不要加回。事件落库走 `api.insert_task_events()`，费用回写走 `api.rollup_task_cost()`，明细只进用量账本。
