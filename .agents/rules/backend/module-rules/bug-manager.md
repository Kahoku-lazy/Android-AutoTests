# bug-manager

改这个模块时会碰到别的模块，代码里看不出的边界：

- 只读 `task_list.Task`、`TaskEvent` 和 `case_identity`。不 import `task_list` 的 views 或 runner，也不修改任务状态、结果或验收结论。
- `task_id` 是快照。用唯一约束 `(task_id, category, source_ref)`，不建会级联删除审计记录的外键。
- 自动登记失败只记日志。不得让台账写入失败影响 `task_list` 的任务终态。
- `task_list` 只在终态后调用 `bug_manager.api.record_task_bugs`。本 App 不依赖前端或引擎。
