## 1. 实现

- [x] 1.1 `AgentTaskListAPIView` 响应增加基于全部可见任务的 `stats` 字段，保持列表 SQL ≤5；补充/更新 `tests/task/api/test_task_list_creator.py` 断言列表统计与 SQL 预算，运行该测试通过。
- [x] 1.2 前端 `TaskListResponse` 增加可选 `stats`，`useTaskList.load()` 在列表携带统计时跳过独立统计请求、缺失时保留回退；补充前端用例并运行 `useTaskList.spec.ts` 通过。
- [x] 1.3 运行 `python -m pytest -c tests/pytest.ini tests/task tests/report`、ruff check/format、`python utils/gen_arch_stats.py --check-boundaries`、前端 build/typecheck 与 `openspec validate merge-task-list-stats`。
