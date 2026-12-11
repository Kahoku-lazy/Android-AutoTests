## 1. 后端：归属反查

- [x] 1.1 `backend/apps/task_list/api.py` 新增 `locate_report_tasks(locators)`：`result__contains=run` 粗筛 + 精确比对 `report_run`/`report_name`（stem 归一）。验证：`python -m pytest -c tests/pytest.ini tests/report -q` 通过
- [x] 1.2 `backend/apps/ai_assistant/api.py` 新增 `locate_report_messages(pairs)`：按 `(thread__thread_id, report_id)` 反查消息，返回 `(assistant_id, thread_id, report_id)`。验证：`python -m manage check` 通过
- [x] 1.3 `detach_report_locators` 改 `bulk_update` 并返回实际变更数（已有）。验证：`tests/task` 通过

## 2. 后端：视图与文件层硬化

- [x] 2.1 `views_report_cleanup.py::ReportDeleteAPIView` 重写：`items` 去重 + 上限 200（超限 400）；SOP 走 `locate_report_tasks`、agent 走 `locate_report_messages`；命中 0 条或含非终态 → failed；删除后解绑命中归属，解绑 0 条 → failed。验证：改写 `tests/report/integration/test_report_delete_api.py`（伪造 task_id 不再影响、幽灵行不再出现、运行中拒绝）
- [x] 2.2 `ReportClearAPIView`：只解绑本次成功删除的 locator。验证：同文件补「部分失败不解绑」用例（monkeypatch 让某个目录删除失败）
- [x] 2.3 `engines/backend_bridge/reports/artifacts.py`：`clear_reports()` 加运行目录名白名单并返回成功删除的路径。验证：临时根下放一个非运行命名目录，清空后它仍在
- [x] 2.4 `AgentTaskBulkDeleteAPIView`：`ids` 正整数校验（排除 bool）、去重、≤200、`visible_tasks` 过滤、逐条 try/except。验证：`tests/task/api/test_task_bulk_delete.py` 覆盖越权、非法 id、超限、去重

## 3. 契约与前端

- [x] 3.1 `api_docs.py::OVERRIDES` 补 4 条、修正 lookup 归一化（原表全部失效）并重生成 OpenAPI。验证：`python -m utils.check_gates --only openapi-schema` 通过，4 条 summary 不再是「删除任务/清空任务」
- [x] 3.2 `viewer/index.vue` 结论三态（PASS / FAIL / verdict 原文）、`ReportTree.vue` 0 值不渲染。验证：`npx vitest run tests/report-generator` 42 条全绿（补 2 条用例）

## 4. 门禁与回归

- [x] 4.1 `python -m run check` 34 项全绿
- [x] 4.2 后端 `pytest tests/report tests/bug_ticket tests/task/api/test_task_bulk_delete.py -q` 45 条通过；前端 `vitest run tests/report-generator` 42 条通过
- [x] 4.3 真机/接口复验：伪造 task_id、运行中报告、批量删他人任务、非法 ids 四类场景实测（结果见 run 记录）
