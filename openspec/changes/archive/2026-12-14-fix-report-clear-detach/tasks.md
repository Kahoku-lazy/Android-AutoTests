## 1. 台账定位 helper（P0）

- [x] 1.1 `backend/apps/ai_assistant/api.py`：新增 `report_locator_triples()`，返回去重的 `(assistant_id, thread_id, report_id)`；空段过滤。验证：实测 40 条消息 → 40 个三元组，清空后返回空。
- [x] 1.2 `backend/apps/task_list/api.py`：新增 `report_locator_pairs()`，返回去重的 `(run, stem)`；只认 `parse_task_result` 里同时有 `report_run` 与 `report_name` 的任务。验证：SOP 用例 1 条 → 1 个二元组。

## 2. 清空改为台账驱动（P0）

- [x] 2.1 `backend/apps/task_list/views_report_cleanup.py` 的 `ReportClearAPIView`：先调 `artifacts.clear_reports()` 清孤儿目录（结果只写日志），再按三元组 / 二元组逐条 `delete_agent_report` / `delete_sop_report`，成功即 `detach_reports([pair])` / `detach_report_locators([task ids])`；`OSError`/`ValueError` 计 `failed` 并保留该条。验证：产物缺失时 `deleted` = 台账份数、`failed` = 0，台账 0 行。
- [x] 2.2 返回结构不变（`{deleted, failed}`），`deleted` = 解绑份数。验证：真实环境 `deleted=40`、`failed=0`，台账 40 → 0。

## 3. 测试与门禁

- [x] 3.1 `tests/report/integration/test_report_delete_api.py` 新增「产物已缺失仍能清空」用例：助手消息带 `report_id`、磁盘无目录 → 清空前台账 1 行、清空后 `deleted=1`/`failed=0`、消息 `report_id` 清空、台账 0 行。验证：该用例通过。
- [x] 3.2 既有三条清空用例（正常清空 / 跳过非运行目录 / 失败保留定位）不回归。验证：`tests/report` 39 条全绿。
- [x] 3.3 `ruff check` + `ruff format --check`（3 个改动文件）通过；`manage.py check` 无 issue。
- [x] 3.4 `openspec validate fix-report-clear-detach --strict` 通过。

## 4. 实测

- [x] 4.1 在真实环境点「调试 · 清空」：`POST /api/reports/clear/` → `{"deleted":40,"failed":0}`；`GET /api/reports/` 由 40 行变 `total: 0`，概览计数全 0，任务与助手消息仍在。验证：`temps/after-report-clear.png`（「暂无报告」空态）。
- [x] 4.2 再点一次幂等：`{"deleted":0,"failed":0}`，台账仍 0 行。
