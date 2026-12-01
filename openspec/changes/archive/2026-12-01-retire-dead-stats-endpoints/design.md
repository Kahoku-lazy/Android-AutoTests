## Context

见 proposal.md - Why。方案依赖的现状事实：

1. `/api/devices/stats/`（`DeviceStatsAPIView`）与 `/api/cases/stats/`（`CaseStatsAPIView`）在 `backend/apps/dashboard/urls.py` 注册；前端 `src/**` 零调用，全仓除一张历史审计文档外无引用。
2. `CaseStatsAPIView` 的响应含 `enabled=total`、`disabled=0` 两个伪字段；`_user_cases_q` 只被它使用。
3. `/api/tasks/stats/`（`AgentTaskStatsAPIView`）被 `frontend/src/modules/task-list/api/tasks.ts` 调用；它的响应在 `api.task_stats(...)` 之外额外塞了 `"agents": []`。
4. `openspec/openapi.yaml` 是 `api-contract-coverage` 的基线，`python -m run check` 会比对「Django URLconf 的业务路径」与「基线」以及「基线 vs 现场生成」，改路由必须同步再生基线。
5. `openspec/specs` 里没有任何能力规格提到这三个端点（`grep devices/stats|cases/stats|tasks/stats` 为空）。

## Goals / Non-Goals

**Goals:**

- 删掉两个无消费者、无规格的统计端点与其专属依赖。
- 清掉 `/api/tasks/stats/` 的 `agents` 残留键，同时保证 `/tasks` 页面行为不变。
- 让 OpenAPI 基线与 URLconf 重新一致。

**Non-Goals:**

- 不改 `/api/dashboard/stats/`（已由 `unify-dashboard-contract` 收敛）。
- 不改 `/api/tasks/stats/` 的其它字段与统计口径。
- 不重构任务统计实现，也不动 `task_list` 的其它端点。
- 不做前端清理（前端本就没有调用）。

## Decisions

1. **删除而不是保留。** 两个端点零调用、无规格，保留只会继续制造「看起来有人用」的误导，并让 dashboard 的计数逻辑多出两份副本。备选「保留但标 deprecated」需要额外注释与维护成本，且注释在 AGENTS 里本就不允许。
2. **两个端点 + 一个残留键合并成一张单。** 同一次改动、同一次基线再生；拆成两张只会让 OpenAPI 门禁跑两遍、基线冲突两次。
3. **`skip_specs: true`。** 三个端点均无能力规格覆盖，删除它们不改变任何已承诺行为；规格写着的东西才需要 delta，删未承诺的接口表面不需要。备选「补一条接口清单规格再删」是给一次性清理加永久文档负担。
4. **基线用门禁同款命令再生**（`python -m manage spectacular --file openspec/openapi.yaml --validate --fail-on-warn`），避免手改 YAML；再生后必须检查 diff 只包含本次两条路径的删除。

## 模块防火墙自检

- 跨 App import：只删 `dashboard` 内部视图、路由与共享标签；不新增跨 App 依赖。
- 写库：无 INSERT/UPDATE/DELETE。
- 契约：响应信封不变；`/api/tasks/stats/` 只少一个无消费者键。
- 前端：无改动。

## Risks / Trade-offs

- **[有未入库的脚本依赖这两个端点]** → 全仓 grep（frontend / tests / tools / dev_docs）只命中一张历史审计文档；proposal 已标 **BREAKING**，外部调用方改用 `/api/dashboard/stats/` 的同名字段。
- **[基线再生会把别人未提交的接口改动一起带进来]** → 再生后逐行检查 `git diff openspec/openapi.yaml`，只允许本次两条路径的删除。
- **[`/tasks/stats/` 少 `agents` 键导致前端类型不匹配]** → 前端 `tasks.ts` 的响应类型里 `agents` 为可选/未使用；`npm run typecheck` + `npm run test -- task-list` 验证。
- **[`api-contract-coverage` 门禁反向失败]** → 该门禁只检查「URLconf ⊆ 基线」，删除路由不会产生缺失；基线同步后两侧一致。

## Migration Plan

1. 先删视图与路由（此前后端仍可回滚单文件）。
2. 再删 `api_docs` 标签与 `agents` 键。
3. 再生基线并跑门禁。
4. 回滚：逐条 revert；基线用同一条命令再生即可恢复。
