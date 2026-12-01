## 1. 后端口径

- [x] 1.1 `backend/apps/task_list/api.py::_status_buckets`：`failed` 先取出，`finished = success + failed`，`success_rate = success / finished`
- [x] 1.2 新增 `tests/task/api/test_task_stats_outcomes.py`：走 `/api/tasks/stats/` 灰盒，覆盖「取消/中断不计入成功率」「全失效时成功率为 0 且 finished 为 0」

## 2. 前端展示

- [x] 2.1 `modules/task-list/helpers/task-stats.ts`：新增 `executedCount` / `activeCount` / `invalidCount` 三个派生函数
- [x] 2.2 `modules/task-list/components/TaskStatsStrip.vue`：卡片 3 → 5，按「总任务 / 执行完成 / 成功率 / 执行中 / 失效任务」排布，补子标题与配色、形状、倾斜；骨架屏同步 3 → 5

## 3. 验证

- [x] 3.1 `python -m pytest -c tests/pytest.ini tests/task/api/test_task_stats_outcomes.py`（2 passed）
- [x] 3.2 `python manage.py check`（0 issues）
- [x] 3.3 `cd frontend && npm run lint:styles` 与 `npx vue-tsc --noEmit` 通过
- [x] 3.4 真实页面截图：总任务 30 / 执行完成 27 / 成功率 77.8% / 执行中 0 / 失效任务 3；27 + 0 + 3 = 30 自洽
- [x] 3.5 `openspec validate task-list-kpi-outcomes`

## 4. 收尾

- [x] 4.1 交付说明里写清「执行完成 = 成功 + 失败」的假设与改法
