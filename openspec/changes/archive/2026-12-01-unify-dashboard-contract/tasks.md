## 1. 契约落地

- [x] 1.1 新增 `backend/apps/dashboard/serializers.py`：`DashboardStatsSerializer` 及嵌套的 `CasesSerializer`、`AiUsageSerializer`、`ChartsSerializer`、`CaseBreakdownItemSerializer`、`RecentTaskSerializer`、`OpsSerializer`；字段 MUST 按**当前响应**写（`cases` 此时仍含 `enabled`），2.x 删除字段时三处同步收缩，避免契约守护在第 1 步就红；验证：`python manage.py check` 0 issues、`ruff check backend/apps/dashboard` 通过。
- [x] 1.2 `DashboardStatsAPIView` 的 `@extend_schema` 改为 `responses=DashboardStatsSerializer`，移除 `OpenApiTypes.OBJECT`；验证：`python manage.py spectacular --file temps/schema.yaml` 生成后，`dashboard/stats` 段落含 `devices`、`cases`、`ai_usage` 的具体字段定义。
- [x] 1.3 新增 `tests/arch/unit/test_dashboard_contract_parity.py`：解析 `DashboardStatsSerializer` 的顶层字段与 `frontend/src/shared/types/dashboard.ts` 中 `DashboardRawData` 的顶层键，断言两侧集合相等；验证：用例通过，并临时删掉 TS 中一个键确认用例会红后还原。
- [x] 1.4 用真实响应校验 serializer：构造一份 `payload`，`DashboardStatsSerializer(instance=payload).data` 的键集合 MUST 与 `payload` 相同；验证：用例通过（这条拦住「文档一套、实现一套」）。

## 2. 字段语义修正

- [x] 2.1 `backend/apps/dashboard/views.py` 删除 `case_enabled` 与 `cases.enabled`；验证：响应 `cases` 只剩 `total` 与 `breakdown`，`python -m pytest -c tests/pytest.ini tests/dashboard -m "unit or integration"` 通过。
- [x] 2.2 前端同步删除 `CaseBreakdownItem`/`DashboardStats.cases.enabled` 与 `DEFAULT_STATS` 中的 `enabled`，并同步 `frontend/tests/dashboard/p0/useDashboardStats.spec.ts`（fixture 与 `toEqual` 期望）、`p0/overviewCards.spec.ts`、`p1/DashboardView.logic.spec.ts` 三处 `enabled`；验证：`npm run typecheck` 与 `npm run test -- dashboard` 均通过。
- [x] 2.3 `system_status` 改为「`devices.online > 0` 才 `normal`，否则 `no_devices`」；验证：新增用例覆盖空设备表与单台离线设备两种输入，均返回 `no_devices`。
- [x] 2.4 页脚文案与状态值绑定；验证：`npm run test` 中仪表盘页脚用例通过（`no_devices` → 「无设备连接」）。
- [x] 2.5 前端 `OpsCounts` 删除已不存在的 `agents` 键，与响应的 `users` / `models` 两键对齐；验证：`npm run typecheck` 通过，契约守护用例的字段集合比较通过。

## 3. 任务统计口径收敛

- [x] 3.1 `backend/apps/task_list/api.py` 的 `task_stats` 增加可选 `since: datetime | None = None`，今日数 MUST 与状态桶由同一条分组查询产出（`Count("id", filter=Q(created_at__gte=since))`），MUST NOT 新增第二条查询（当前普通/运营身份已顶到 14/15 条预算）；验证：`python -m pytest -c tests/pytest.ini tests/task -m "unit or integration"` 通过，且 `tests/dashboard` 的 SQL 预算守护仍通过。
- [x] 3.2 dashboard 改用 `task_stats(tasks_qs, since=today_start)`，`runs.active` / `runs.pending` / `ai_usage.task_count` 取同一份结果；`ai_usage_stats` 的 `tasks` 改为必填并去掉 `workflow_task_counts` 回退，同步 `tests/dashboard/api/test_dashboard_agent_usage.py` 的单参调用；验证：`grep -R "workflow_task_counts" backend/ tests/` 0 命中，`python -m pytest tests/dashboard` 通过。
- [x] 3.3 新增一致性用例：同一批 `assistant_sop` 任务下，`/api/dashboard/stats/` 的任务总数、运行中、排队与 `/api/tasks/stats/`（`AgentTaskStatsAPIView`）相等；验证：用例通过。
- [x] 3.4 六种状态归属用例：`completed/failed/interrupted/cancelled/running/pending` 各一条时，「运行中」只计 1、「排队」只计 1；验证：用例通过。

## 4. 测试与门禁

- [x] 4.1 后端门禁；验证：`python manage.py check` + `ruff check backend/apps/dashboard backend/apps/task_list` + `ruff format --check` + `python -m pytest -c tests/pytest.ini tests/dashboard tests/task tests/arch -m "unit or integration"` 通过。
- [x] 4.2 前端门禁；验证：`npm run typecheck` + `npm run build` + `npm run test` 通过。
- [x] 4.3 接口文档自检；验证：`/api/swagger/` 的仪表盘统计接口能展开字段，`/api/schema/?format=openapi-json` 中该响应不是空对象。
- [x] 4.4 规格校验；验证：`openspec validate unify-dashboard-contract --strict` 通过。
