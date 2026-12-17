## Why

任务页存在未终态任务时每 10 秒轮询一次列表，当前前端在同一轮询周期内先请求 `GET /api/tasks/`、再单独请求 `GET /api/tasks/stats/`。两次请求分别经过鉴权中间件并重复构造可见任务查询，列表接口已经具备组装统计的上下文，合并后可以把轮询 HTTP 请求数减半。

## What Changes

- `GET /api/tasks/` 响应新增 `stats` 字段，口径与现有 `GET /api/tasks/stats/` 完全一致，基于当前用户全部可见任务统计，不受列表的 workflow/status 筛选影响。
- 任务页轮询优先使用列表响应中的 `stats`，响应含 `stats` 时不再发起独立的统计请求；旧响应缺少 `stats` 时保留回退调用统计接口的兼容逻辑。
- 保留 `GET /api/tasks/stats/` 接口供现有调用方使用。
- 保持任务列表单次请求 SQL 不超过 5 条（新增的统计聚合查询计入预算），保持 `tasks[]` 字段与值不变。

## 关联文档

无关联 PRD 编号；本次基于现有 `task-list-module` 的查询预算与统计同源刷新要求，减少轮询往返。

## Capabilities

### New Capabilities

### Modified Capabilities

- `task-list-module`: 任务列表响应同时返回统计，任务页轮询复用该统计而不重复请求统计接口。

## Impact

- `backend/apps/task_list/views.py`：任务列表响应增加 `stats`。
- `frontend/src/modules/task-list/composables/useTaskList.ts`、`frontend/src/shared/types/ai.ts`：使用列表统计并按需回退。
- 测试：`tests/task/api/test_task_list_creator.py`、`frontend/tests/task-list/p0/useTaskList.spec.ts`。
- 兼容性：响应仅新增字段；单独统计接口和任务列表既有字段不变。
