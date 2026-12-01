## 1. 删除两个死端点

- [x] 1.1 `backend/apps/dashboard/views.py` 删除 `DeviceStatsAPIView`、`CaseStatsAPIView` 与只被它们使用的 `_user_cases_q`、以及 `AutomationCase` / `FunctionalCase` / `CaseProject` 直读 import（删除前逐个 grep 确认无其它引用）；验证：`python -m manage check` 0 issues、`ruff check backend/apps/dashboard` 通过。
- [x] 1.2 `backend/apps/dashboard/urls.py` 删除 `devices/stats/` 与 `cases/stats/` 两条路由及其 import；验证：`grep -R "DeviceStatsAPIView\|CaseStatsAPIView" backend/` 0 命中，`python -m manage check` 通过。
- [x] 1.3 `backend/shared/api_docs.py` 删除 `"cases/stats"` 标签（`"devices/stats"` 本就没有标签）；验证：`grep -R "cases/stats\|devices/stats" backend/ frontend/ tests/ tools/` 只剩本次变更记录。

## 2. 清掉 tasks/stats 的 agents 残留

- [x] 2.1 `backend/apps/task_list/views.py` 的 `AgentTaskStatsAPIView` 去掉 `data["agents"] = []`；验证：响应只剩 `api.task_stats(...)` 的字段，`python -m pytest -c tests/pytest.ini tests/task -m "unit or integration"` 通过。
- [x] 2.2 前端确认 `tasks.ts` 与 `/tasks` 页面不读 `agents`；验证：`cd frontend && npm run typecheck && npm run test -- task-list` 通过。

## 3. 基线与门禁

- [x] 3.1 再生 OpenAPI 基线；验证：`python -m manage spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 成功，且 `git diff --stat openspec/openapi.yaml` 只显示两条路径被删除。
- [x] 3.2 跑覆盖门禁；验证：`python -m utils.check_openapi_coverage` 退出码 0，输出「业务路径全部已文档化」。
- [x] 3.3 跑 `python -m run check` 的 OpenAPI 一致性项；验证：基线 vs 现场生成一致，无「接口改了但基线没更新」告警。

## 4. 回归与收尾

- [x] 4.1 架构守护；验证：`python -m pytest -c tests/pytest.ini tests/arch -m unit` 通过（前端调用仍能全部解析）。
- [x] 4.2 仪表盘与任务回归；验证：`python -m pytest -c tests/pytest.ini tests/dashboard tests/task -m "unit or integration"` 通过。
- [x] 4.3 规格校验；验证：`openspec validate retire-dead-stats-endpoints --strict` 通过（`skip_specs` 生效）。
