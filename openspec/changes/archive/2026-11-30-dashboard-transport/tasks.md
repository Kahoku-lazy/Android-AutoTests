## 1. 后端：聚合复用与单飞

- [x] 1.1 `backend/apps/dashboard/views.py` 新增进程内缓存：`_STATS_CACHE[(user_id, is_operator)] = (expires_at, payload, etag)`，`threading.Lock` 保护，窗口 `_STATS_TTL = 30.0`；验证：`ruff check backend/apps/dashboard` 通过。
- [x] 1.2 单飞：每键一把 `threading.Lock`，进入后双重检查缓存；并发未命中只执行一次聚合；验证：新增并发用例断言构建函数只被调用一次。
- [x] 1.3 聚合抽成 `_build_stats_payload(user_id)` 纯函数，视图只负责缓存、ETag 与响应；验证：`DashboardStatsAPIView.get` 内不再直接串 10 个聚合调用。

## 2. 后端：ETag 与 304

- [x] 2.1 `_payload_etag(payload)`：`sha1(json.dumps(去掉 last_updated 的 payload, sort_keys=True, default=str))`，返回带引号的强校验器；验证：同一 payload 两次调用 etag 相同，改动任一字段后不同。
- [x] 2.2 `get()` 返回响应时写 `ETag` 头；`If-None-Match` 命中则返回 `HttpResponse(status=304)` 且空体；验证：新增用例断言 304 且 `response.content == b""`。

## 3. 后端：首屏活动并入

- [x] 3.1 payload 增加 `recent_activities`（`platform_activities(user_id, limit=10)`）；验证：新增用例断言字段存在且为列表。
- [x] 3.2 `/api/dashboard/activities/` 保持不变（历史分页）；验证：既有用例通过。

## 4. 前端：条件请求与首屏合并

- [x] 4.1 `modules/dashboard/api.ts`：`fetchDashboardStats(etag?)` 携带 `If-None-Match`，并设置 `validateStatus` 允许 304；验证：`npm run typecheck` 通过。
- [x] 4.2 `useDashboardStats.ts`：记住上一次 `etag`；收到 304 时直接返回、不映射不写 `ref`；不再并行请求 `/activities/`，首屏活动取 `payload.recent_activities`；验证：新增用例覆盖 304 与合并字段。
- [x] 4.3 `mapStatsResponse` 增加 `activities` 字段映射；验证：既有 `useDashboardStats` 用例通过。

## 5. 口径同步

- [x] 5.1 修正 `openspec/changes/dashboard-read-path` 的缓存窗口口径（10 秒 → 与本变更对齐的 30 秒，并以 304 为主）；验证：`openspec validate dashboard-read-path --strict` 仍通过。

## 6. 门禁

- [x] 6.1 后端：`python -m pytest -c tests/pytest.ini tests/dashboard -m "unit or integration"` 通过；`ruff check backend/apps/dashboard` + `ruff format --check` 通过。
- [x] 6.2 前端：`npm run typecheck`、`npm test` 通过。
- [x] 6.3 规格：`openspec validate dashboard-transport --strict` 通过。
