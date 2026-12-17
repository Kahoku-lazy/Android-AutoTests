## Context

当前 [views.py](/D:/Github/Android-AutoTests/backend/apps/task_list/views.py) 的列表接口与统计接口各自调用 `visible_tasks(user_id)` 并分别做一次查询；前端 [useTaskList.ts](/D:/Github/Android-AutoTests/frontend/src/modules/task-list/composables/useTaskList.ts) 的 `load()` 在列表成功后再次 `await loadStats()`，造成每个 10 秒轮询周期两个 HTTP 请求和一次重复的鉴权/可见范围构造。动机见 proposal.md。

## Goals / Non-Goals

**Goals:**

- 列表响应一次返回 `stats`，前端运行态轮询复用，不新增定时器或请求。
- 统计口径与独立统计接口保持一致，且不受列表筛选参数影响。
- 保持列表 SQL 预算 ≤5 和 `tasks[]` 既有字段不变。

**Non-Goals:**

- 不移除 `GET /api/tasks/stats/` 接口。
- 不改变任务列表筛选、统计计算逻辑和前端统计展示样式。
- 不调整轮询间隔、路由停止或页面隐藏暂停逻辑。

## Decisions

- 后端在 `AgentTaskListAPIView.get` 中先保存未筛选的 `visible = api.visible_tasks(user_id)`，列表查询基于其筛选副本，统计使用 `api.task_stats(visible)`；这样统计口径与独立接口一致。新增一次聚合 SQL 后，列表请求为任务查询、附件预取、创建人解析、工作流选项、统计聚合共 5 条，符合既有预算。
- 前端 `TaskListResponse.data` 增加可选 `stats?: TaskStats`；`load()` 在 `data.data.stats` 存在时直接写入 `stats` 并跳过 `loadStats()`，缺失时保持回退调用。删除、清空、重跑等本地操作后的原有统计刷新路径暂不改动，降低行为变化面。
- 不新增定时器、不改变 API 路径和响应信封；独立统计接口与既有类型保持兼容。

## 模块防火墙自检

- 只改动 `task_list` 自身视图、task_list 前端模块和共享类型定义；后端只通过 `task_list.api` 获取统计。
- 不新增跨 App import，不触碰其它 App 的写库路径，前端不直连数据库。

## Risks / Trade-offs

- [列表响应体积增加] → `stats` 仅含固定几项计数，远小于 `tasks[]` 体积；换来少一次请求。
- [列表 SQL 从 4 条变 5 条] → 仍在既有预算 5 条内；统计聚合已使用现有索引前缀。
- [旧客户端/旧响应兼容] → `stats` 是新增可选字段；前端在字段缺失时仍按原路径请求统计接口。
