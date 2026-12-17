## 1. 任务列表查询优化

- [x] 1.1 补齐列表序列化的 `.only()` 字段，批量构建工作流名称映射并改为按 `Task.workflow_id` 精确筛选；运行 `python -m pytest -c tests/pytest.ini tests/task/api/test_task_list_creator.py` 并通过新增的查询预算与精确筛选测试。
- [x] 1.2 为 `Task` 增加列表、派发、巡检、工作流筛选与报告盘点所需复合索引，新增回填历史 `workflow_id` 的迁移，并让重跑任务写入解析出的工作流编号；运行 `python manage.py check`、`python manage.py makemigrations --check` 与相关迁移测试。

## 2. 报告访问优化

- [x] 2.1 将报告文档与媒体接口的归属校验改为按 `run + name` 直接定位当前用户任务，不再构建全量报告盘点，保持取消任务与越权 404 语义；运行 `python -m pytest -c tests/pytest.ini tests/report/integration/test_report_document_api.py` 并通过新增的直查回归测试。
- [x] 2.2 为报告文档解析增加按路径、修改时间和大小失效的进程内 LRU 缓存，补充文件更新后失效测试；运行 `python -m pytest -c tests/pytest.ini tests/report/`。

## 3. 前端轮询优化

- [x] 3.1 任务页在页面隐藏时停止轮询、恢复可见时立即补拉并清理可见性监听；运行 `npm test -- frontend/tests/task-list/p0/useTaskList.spec.ts` 或对应 vitest 目标并通过新增测试。
- [x] 3.2 前端类型检查与构建验证：在 `frontend/` 下运行 `npm run build` 与 `npm run lint:styles`。

## 4. 整体验证

- [x] 4.1 运行后端静态检查与受影响的完整测试集（`python manage.py check`、`ruff check`、`python -m pytest -c tests/pytest.ini tests/task tests/report`），确认无回归。
- [x] 4.2 运行边界检查 `python utils/gen_arch_stats.py --check-boundaries`，确认跨 App 依赖方向未被改变；核对 `openspec validate optimize-task-polling-report-access` 通过。
- [x] 4.3 修复任务提交测试未挂载 connectable_device 及 mock 缺少 include_all 参数导致的既有失败；运行 python -m pytest -c tests/pytest.ini tests/task tests/report 全部通过。
