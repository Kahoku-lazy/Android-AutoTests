## 1. 后端：产物删除与定位解绑

- [x] 1.1 新增 `backend/apps/report_generator/report_artifacts.py`：`delete_sop_report(run, name)`、`delete_agent_report(assistant_id, thread_id, report_id)`、`clear_reports()`；路径段校验 + `stem` 白名单 + `missing_ok` 幂等。验证：临时目录脚本（放 `temps/`，不入库）构造 `run/stem.*` 全量文件后调用，断言全部删除且同目录无关文件仍在
- [x] 1.2 新增 `task_list/api.py::detach_report_locators(task_ids)`（解析 `result`、删 `report_run`/`report_name`、`dump_task_run_payload` 写回、`update_fields=["result"]`）与 `ai_assistant/api.py::detach_reports(pairs)`（按 `(thread_id, report_id)` 清 `report_id`）。验证：`python -m pytest -c tests/pytest.ini tests/report tests/task` 通过（由 1.5 用例覆盖）
- [x] 1.3 新增视图与路由：`POST /api/reports/delete/`（body `items`）、`POST /api/reports/clear/`、`POST /api/tasks/delete/`（body `ids`）；全部 `{status,data}` 信封、返回 `{deleted, failed}`；`tasks/delete/` 与集合路由同段。验证：`python -m manage check` 通过，`python -m utils.gen_arch_stats --check-boundaries` 通过
- [x] 1.4 重生成 OpenAPI 基线。验证：`python -m manage spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 后 `python -m utils.check_gates --only openapi-schema` 通过
- [x] 1.5 后端用例：新增 `tests/report/integration/test_report_delete_api.py`（单删 SOP 行、删智能体行、清空、非法定位、重复删除幂等）与 `tests/task/api/test_task_bulk_delete.py`（批量删两条 + 不可见 id 计入 failed + 媒体清理）。验证：`python -m pytest -c tests/pytest.ini tests/report tests/task` 全绿

## 2. 前端：报告台账

- [x] 2.1 `modules/report-generator/api.ts` 增 `deleteReports(items)` / `clearReports()`，`types.ts` 增响应类型。验证：`cd frontend; npm run typecheck` 通过
- [x] 2.2 `constants.ts` 列集合首列加 `{type:"selection",width:48}`；`index.vue` 绑定 `@selection-change`、`reserve-selection`，加 `删除所选（N）` 与 `调试 · 清空`（danger `ConfirmButton`，无数据/无勾选时禁用）。验证：新增 `frontend/tests/report-generator/p0/report-list-actions.spec.ts` 覆盖勾选后按钮可用、确认后调用接口、取消不发请求
- [x] 2.3 `useReportInventory.ts` 新增 `removeSelected` / `clearAll`：成功后清空勾选、`load()`、页码回夹；`failed > 0` 时提示成功与失败条数。验证：同一用例断言列表刷新与提示文案
- [x] 2.4 删除后空态与 KPI 归零。验证：用例断言删除后概览计数与空态文案

## 3. 前端：任务清单

- [x] 3.1 新增 `modules/task-list/components/TaskTableToolbar.vue`，把新建任务、工作流/状态筛选、`删除所选（N）`、`调试 · 清空` 迁入；`TaskBoard.vue` 只保留表格与弹窗。验证：`npx vue-tsc --noEmit` 通过，`TaskBoard.vue` 行数 < 500（`python -m utils.check_gates --only vue-file-size` 通过）
- [x] 3.2 `api/tasks.ts` 增 `deleteTasks(ids)`；`useTaskList.ts` 增 `removeSelected(ids)`：调用接口、清勾选、`load()`、页码回夹、部分失败提示。验证：新增 `frontend/tests/task-list/p0/task-board-selection.spec.ts` 覆盖勾选/取消/确认/部分失败
- [x] 3.3 `TaskBoard.vue` 表格首列加 `{type:"selection"}`，与既有 `row-key="id"` 组合保证跨页保留。验证：同一用例断言勾选两条后 `删除所选（2）` 可用、确认后行消失

## 4. 门禁与真机验收

- [x] 4.1 全量门禁。验证：`python -m run check` 阻塞项全绿（含 ruff、prettier、`vue-file-size`、`silent-except`、`openapi-schema`）；实测 34/34 阻塞项通过
- [x] 4.2 测试。验证：`python -m pytest -c tests/pytest.ini -m "unit or integration or api"` 690 passed / 3 failed（3 条均为既存红、目标文件未改动：`engines/ae_harness/event/aligned.py` 契约 ×2、`backend/apps/model_config/views.py` 的 `.save` 误报 ×1），`cd frontend; npx vitest run tests/report-generator tests/task-list` 全绿
- [x] 4.3 真机复核：①勾选两份报告删除 → 行消失、`logs/agents` 对应目录消失、任务卡报告按钮消失 ②`调试 · 清空` → 台账空、KPI 归零、磁盘回收 ③任务清单勾选两条删除 → 列表与库无残留、统计同步 ④非法定位（`../`）不删文件 ⑤取消确认不发请求
