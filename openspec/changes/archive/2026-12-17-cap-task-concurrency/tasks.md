## 1. 配置与调度实现

- [x] 1.1 在 `backend/config/settings.py` 增加 `TASK_MAX_CONCURRENT`（环境变量，默认 4，最小 1），在 `.env.example` 增加配置说明；运行 `python manage.py check` 通过。
- [x] 1.2 在 `backend/apps/task_list/api.py` 增加全局容量检查与 `dispatch_pending_tasks()`，让 `dispatch_device`、`dispatch_case_authoring` 遵守上限，并在终态、删除和释放路径调用统一补位；在 `task_runner.py` 的释放/取消兜底接入补位，运行受影响的 task/report 测试。

## 2. 测试与验证

- [x] 2.1 在 `tests/task/api/` 新增并发调度灰盒用例，覆盖容量已满跨设备排队、任务结束跨设备补位、同设备 FIFO、无设备补位和配置下限 clamp；运行 `python -m pytest -c tests/pytest.ini tests/task` 通过。
- [x] 2.2 运行 `python -m pytest -c tests/pytest.ini tests/task tests/report`、ruff check/format、`python utils/gen_arch_stats.py --check-boundaries` 与 `openspec validate cap-task-concurrency`。
