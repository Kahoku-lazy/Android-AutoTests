## Context

报告删除现在的实现（[views_report_cleanup.py](backend/apps/task_list/views_report_cleanup.py)）信任客户端 `task_id`：先删产物、再按这个 id 解绑。审查实证了三条后果——伪造 `task_id` 会留下「产物已删、台账仍有行」的幽灵行；可删除运行中的 run；agent 行可凭 id 删任意助手目录。批量删任务走 `_visible_task`（只按 id 取），可越权删他人任务，且没有逐条异常隔离、没有数量上限。清空的目录遍历没有白名单；OpenAPI summary 由 `api_docs.TAILS` 的 `clear`/`delete` 固定文案生成，新端点被标成任务。

## Goals / Non-Goals

**Goals:**

- 删除的归属由服务端按 locator 反查，客户端只提供定位。
- 只有终态任务的报告可删；零解绑算失败，杜绝幽灵行。
- 清空可重试：失败项不解绑；只清运行目录。
- 批量删任务：可见范围内、逐条隔离、类型与数量受控。
- OpenAPI summary 与新能力一致。

**Non-Goals:**

- 不改报告清单「全库可见」的既有口径（单删/清空仍对全体登录用户开放，属于现有产品模型）。
- 不做软删/回收站。
- 不改 `clear_tasks()`（任务整清空）与 `clear_bugs()` 的全库语义。

## Decisions

### D1 服务端反查归属（SOP）

`task_list/api.py` 新增 `locate_report_tasks(locators)`：按 `result__contains=run` 粗筛任务，再用 `parse_task_result` 精确比对 `report_run` 与 `report_name`（stem 归一），返回命中任务。视图对每个 SOP item：命中 0 条 → `failed`；命中任务含非终态 → `failed`；否则删产物并把命中的 task id 交给 `detach_report_locators`。

### D2 服务端反查归属（智能体）

`ai_assistant/api.py` 新增 `locate_report_messages(pairs)`：按 `(thread__thread_id, report_id)` 精确匹配 `AIAssistantMessage`，返回命中的 `(assistant_id, thread_id, report_id)`。视图只删命中三元组对应的目录，客户端传的 `assistant_id` 不再直接参与删除。命中 0 条 → `failed`。

### D3 零解绑与部分解绑

删除单条后检查 `detach_report_locators` 的返回值；为 0 时该条改判 `failed`（产物已删，但台账不会留行——因为归属本来就没命中，属异常路径）。清空时记录每条成功删除的 locator，只对这些 locator 解绑；失败项保留定位。

### D4 目录白名单

`artifacts.py` 增加 `_is_run_dir(name)`：`^\d{8}_\d{6}(_\d+)?$`。`clear_reports()` 只递归删除命中该命名的子目录（SOP 根）与三级目录（助手根，目录名同样校验），其余跳过并 `backend_log.warning`。

### D5 批量删任务的可见范围与约束

`AgentTaskBulkDeleteAPIView` 改为：`ids` 必须是 list、元素为 `int` 且 `> 0`（`bool` 显式排除）、去重、≤200 条，否则 400；用 `api.visible_tasks(user_id).filter(id__in=ids)` 取任务，缺失的计 `failed`；逐条 `try/except Exception`。

### D6 报告批量删除的约束

`items` 去重（按 locator）且 ≤200 条，超限 400。

### D7 `detach_report_locators` 用 bulk_update

先收集命中任务与 payload，再 `Task.objects.bulk_update(changed, ["result"])`，避免 N 次写库。

### D8 OpenAPI summary

`backend/shared/api_docs.py::OVERRIDES` 增加 4 条：`api/reports/delete/`、`api/reports/clear/`、`api/bugs/clear/`、`api/tasks/delete/`。

### D9 前端两处口径

- 结论：`ok === true → PASS`、`ok === false → FAIL`、`ok` 缺失 → 值显示 `—`，原文进备注行（不默认 PASS，也不把长文本塞进 32px 卡片值）。
- 子目标耗时：`model_ms`/`tool_ms` 为 0 时不渲染该项，避免「模型时间 0s」。

## 模块边界约束

- 归属反查与解绑都在各自 app 的 `api.py`；report cleanup 视图只调 `task_list.api` / `ai_assistant.api`，不跨 App 写 ORM。
- 不改 `.linting` 依赖契约；不新增自定义异常类。

## Risks / Trade-offs

- [反查用 `result__contains` 粗筛] → 命中后再精确比对，误命中不会进入删除路径；任务量大时是一次 LIKE 查询，可接受。
- [运行中报告彻底不可删] → 用户需要等运行结束；确认文案已说明「删除不可恢复」，本次不加排队删除。
- [清空白名单跳过非运行目录] → 残留目录不会自动清，属预期（它们本来就不是报告产物）。
- [上限 200] → 报告台账单页最多 50 条，正常勾选远低于上限；超限返回 400 并提示分批。

## Migration Plan

无数据迁移。`/api/reports/delete/` 的请求体保留 `task_id` 字段但不再使用（兼容旧前端），前端已不依赖它。
