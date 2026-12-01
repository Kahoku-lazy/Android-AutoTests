## Why

仪表盘 app 里还挂着两个从未被前端调用、也没有任何能力规格覆盖的统计端点：`/api/devices/stats/` 与 `/api/cases/stats/`。它们各自复制了一份仪表盘的计数逻辑，其中 `/api/cases/stats/` 还伪造 `enabled` / `disabled` 两个没有语义的字段——正是 `unify-dashboard-contract` 刚从 `/api/dashboard/stats/` 里清掉的那种伪字段。另外 `/api/tasks/stats/` 每次响应都带 `agents: []`，是已退役智能体统计的残留键。三者都属于「接口存在、但没有消费者」，读代码的人会误以为它们还有用。

## What Changes

- **BREAKING**：删除 `DeviceStatsAPIView` 与路由 `/api/devices/stats/`。
- **BREAKING**：删除 `CaseStatsAPIView` 与路由 `/api/cases/stats/`。
- `/api/tasks/stats/` 去掉 `agents: []`，其余字段保持不变（`/tasks` 页面在用）。
- 同步 `backend/shared/api_docs.py` 的端点标签，并重新生成 `openspec/openapi.yaml` 基线。
- 顺带删除只服务这两个死端点的 `_user_cases_q` 与 `AutomationCase` / `FunctionalCase` / `CaseProject` 直读 import。

## 关联文档

无新增 PRD。依据 `openspec/specs/api-contract-coverage`（业务路径必须进基线、基线与 URLconf 必须一致）与 `dev_docs/DEV_TEST/REVIEW-后端废弃代码与技术债审计.md` 的 D-26。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）三个端点都没有能力规格覆盖，本次只删除未承诺的接口表面；因此 `.openspec.yaml` 声明 `skip_specs: true`，不为删除编造需求。

## Impact

- 后端：`backend/apps/dashboard/{views.py,urls.py}`、`backend/apps/task_list/views.py`、`backend/shared/api_docs.py`
- 基线：`openspec/openapi.yaml` 重新生成（删除两条路径）
- 测试：`tests/arch/unit/test_api_path_callers.py`（前端调用仍需能解析）、`utils/check_openapi_coverage.py` 与 `python -m run check` 的 OpenAPI 一致性门禁
- 前端：无改动；`/tasks` 只消费 `/api/tasks/stats/` 中除 `agents` 外的字段
