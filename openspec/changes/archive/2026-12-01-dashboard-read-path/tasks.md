## 1. 用例卡计数改为按 kind 取单表

- [x] 1.1 `backend/apps/case_manager/api_projects.py` 的 `list_projects` 用 `Subquery` 按 `library_kind` 取对应表计数，删除双表 `Count(...) + Count(...)` 注解，保留 `_case_count()` 兜底；验证：`python manage.py check` 0 issues、`ruff check backend/apps/case_manager` 通过。
- [x] 1.2 用 `str(qs.query)` 复核生成的 SQL 不再同时 JOIN `automation_cases` 与 `functional_cases`；验证：打印的 SQL 含单个 `Subquery`（或单表 JOIN），且随项目数线性。
- [x] 1.3 补灰盒用例：一个项目下 3 条自动化 + 5 条功能用例并存时，`/api/cases/projects` 与仪表盘用例卡主数值均为 8；验证：`python -m pytest -c tests/pytest.ini tests/case_manager -m "unit or integration"` 通过。

## 2. 账本取数改造

- [x] 2.1 `backend/apps/dashboard/ai_usage.py` 的日/小时口径改为 `occurred_at__gte` + `occurred_at__lt` 范围过滤，禁止 `__date` / `__date__gte`；验证：`EXPLAIN QUERY PLAN` 输出含 `idx_usage_time`（`SEARCH`）且不含 `SCAN ai_usage_records`。
- [x] 2.2 `ai_usage_stats` 用条件聚合（`Sum(..., filter=Q(...))`）一次取今日/累计 × 已计价/未计价，合并 `_sum_usage` 与 `_unpriced_tokens`；验证：同一批 fixture 下四个数值与改动前逐项相等（golden 断言）。
- [x] 2.3 `ai_daily_series` 的「总量 + 按模型」两条查询合并为一条按 `model` + 日期分组的查询并在内存拆分；验证：该函数内 SQL 条数由 2 降为 1（`CaptureQueriesContext` 断言）。
- [x] 2.4 `ai_task_daily_execution` 改为库内按日期 + 状态分组，不再把 7 天任务全量拉进 Python；验证：SQL 1 条，返回的 `labels/success/failed` 与旧实现逐项一致。

## 3. 视图收口与一致快照

- [x] 3.1 `backend/apps/dashboard/views.py` 只调用一次任务统计，结果传给 `ai_usage_stats`；状态桶与今日新增由同一条分组查询的过滤计数产出，不再单独发今日 `count()`；非运营身份跳过用户计数；验证：SQL 条数较改动前减少 5 条以上（`CaptureQueriesContext` 计数）。
- [x] 3.2 整个聚合包在 `transaction.atomic()` 内，`last_updated` 取聚合开始时刻；验证：并发写入账本的场景下，`ai_usage.total_tokens.total` 与 `charts.ai_tokens` 累计和相等。

## 4. 请求合并（30 秒窗口，复核已上线实现）

- [x] 4.1 复核 `views.py` 的进程内聚合复用：`dict[(user_id, is_operator)] = (monotonic, payload, etag)` + `threading.Lock`，TTL 30 秒（与轮询对齐，已由 `c0d01f3f` 落地），确认与 ETag/304 的组合不会重复序列化；验证：同一进程两次连续请求，第二次聚合相关 SQL 为 0，内容未变时返回 304，`last_updated` 相同。
- [x] 4.2 复核缓存键包含身份：不同 `user_id`、运营与非运营之间互不命中；验证：三组请求的 `cases.breakdown` 与 `ops` 各自正确，不串味。

## 5. 测试与守护

- [x] 5.1 新增 SQL 预算守护用例：`CaptureQueriesContext` 断言运营身份 ≤15 条、普通身份 ≤14 条；验证：新用例通过，并在数据量放大 2 倍后仍通过。
- [x] 5.2 新增索引守护用例：对账本查询执行 `EXPLAIN QUERY PLAN`，断言命中 `idx_usage_time`；验证：新用例通过（SQLite 下断言 `USING INDEX` 与 `SEARCH`）。
- [x] 5.3 新增快照一致性用例：线程持续写账本行，同时请求统计，断言响应内部自洽；验证：连续 20 次请求无一次不自洽。
- [x] 5.4 回归既有 `tests/dashboard/api/**` 与 `tests/task/**` 中依赖任务统计数值的用例；验证：`python -m pytest -c tests/pytest.ini tests/dashboard tests/task -m "unit or integration"` 通过。

## 6. 门禁与实测

- [x] 6.1 后端门禁；验证：`python manage.py check` + `ruff check backend/apps/dashboard backend/apps/case_manager` + `ruff format --check` 通过。
- [x] 6.2 架构边界；验证：`python utils/gen_arch_stats.py --check-boundaries` 通过。
- [x] 6.3 实测预算；验证：在本机 SQLite、`data/` 现有数据量下用 `CaptureQueriesContext` + `time.perf_counter` 记录改动前后的 SQL 条数与耗时，写入 `tasks.md` 的完成备注。
- [x] 6.4 规格校验；验证：`openspec validate dashboard-read-path --strict` 通过。

> **实测（2026-12-01，本机 SQLite、data/ 现有数据量）**：_build_stats_payload 数据语句 22 → 13（普通身份）/ 14（运营身份），HTTP 层含 is_operator 为 14 / 15；耗时 58.3ms / 101.6ms。守护用例：	ests/dashboard/api/test_dashboard_stats_query_budget.py（预算、索引计划、快照自洽、单查询、按日分桶）。
