## Why

仪表盘的数据链路是「每 30 秒把 13 个字段全量重算一次 + 另发一次活动请求」。前端的 30 秒轮询与「数据指纹」比较都发生在**拿到完整响应之后**：请求、传输、映射一分不少，只是省了把结果写回 `ref`。

服务端则没有任何复用：同一用户在同一秒开两个标签页，就并发跑两次全量聚合；数据没变，也照样重算再回一份完整 JSON。`dashboard-read-path` 里设想的「10 秒合并窗口」对这个链路无效——轮询间隔 30 秒大于 TTL，每次轮询必然穿透。

## What Changes

- 统计接口响应头带 `ETag`；请求带 `If-None-Match` 且内容未变时返回 **304 + 空体**，前端不再映射、不再写 `ref`。
- 统计接口按 `(user_id, 是否运营)` 做进程内聚合复用，窗口与前端轮询对齐（默认 30 秒，可配置），并对并发未命中做**单飞**（同键只跑一次聚合，其余等待复用）。
- 统计接口新增 `recent_activities` 字段（首屏 10 条），前端首屏不再单独请求 `/dashboard/activities/`；该端点保留，只服务「查看历史」的分页。
- MUST NOT 改变 `payload` 里既有字段的名称与含义；`last_updated` 仍表示聚合时刻。
- MUST NOT 引入跨进程共享缓存（本平台单进程部署，多进程一致性不在本次范围）。

## 关联文档

`ARCH-仪表盘数据与文件链路-2026-11-30.html`（数据链路图：单端点读聚合、2 个 GET、30s 轮询）。与 `dashboard-read-path` 的关系：本变更只做传输层，`dashboard-read-path` 做查询层；两者的缓存窗口口径以本变更为准。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `dashboard-load-performance`：新增条件请求（ETag/304）与聚合复用（窗口对齐轮询 + 单飞）要求
- `dashboard-activity-timeline`：首屏活动改由统计接口一并返回，活动端点只承担历史分页

## Impact

- 后端：`backend/apps/dashboard/views.py`（ETag、304、进程内缓存、单飞、`recent_activities`）
- 接口：`/api/dashboard/stats/` 新增响应头 `ETag`、可返回 304、新增字段 `recent_activities`；`/api/dashboard/activities/` 语义不变
- 前端：`modules/dashboard/api.ts`、`composables/useDashboardStats.ts`
- 测试：`tests/dashboard/api/` 增加 304、复用、单飞、字段合并用例；`frontend/tests/dashboard/` 增加 304 分支用例
