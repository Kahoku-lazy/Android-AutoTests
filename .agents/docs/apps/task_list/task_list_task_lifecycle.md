# task_list · 任务生命周期

> 归属模块：`backend/apps/task_list` ｜ 类型：模块功能开发说明
> 代码真相源：`backend/apps/task_list/urls.py`、`api.py`、`task_runner.py`、`engine_adapter.py`、`task_cost.py`
> 上级约束：`backend/AGENTS.md` ｜ 模块索引：`backend/apps/AGENTS.md`

## 职责

- 拥有任务、附件、事件、媒体、小时用量五张表：
  `task_tasks` / `task_attachments` / `task_events` / `task_media` / `task_usage_hourly`。
- 提供 `/api/tasks/*`：提交、列表、详情、重跑、关闭、删除、清空、文件上传，以及只读的工作流选项 `GET /api/tasks/workflow-options/`。
- **任务创建入口**：任务清单新建任务弹窗先选已发布工作流，再按 `kind` 选择用例/YAML + 设备或上传文档；提交复用 `/api/tasks/submit/`。平台助手工作流卡不提供任务动作或导航。
- **执行链**：`task_runner` 直接调 `engines.backend_bridge.workflow` 的 `run_bound_sop` /
  `run_bound_goal` / `run_bound_team`（模型、工具、报告目录全部由 `engines.backend_bridge` 装配）。
  `engine_adapter.py` 现在只剩 `resolve_device_serial`（设备序列号解析），**不是**执行链的一环。
- **事件**：`task_events` 表由 `api.insert_task_events()` 批量写入，读侧是 `api.rollup_task_cost()`
  （按 `event_type="ModelCallEndEvent"` 聚合）与 `bug_manager/extract.py`（读 `StepInterruptedEvent`）。
  `event_store.py` 与 `TaskEventSink` **已随 retire-engines-agents 退役**，不要再引用；
  `engines/backend_bridge/event_log.py` 现在只写运行日志，不承担落库。
- **计费**：逐次账在 `usage_ledger`；任务侧 `task_cost()` 只是 `task.cost_total` 的访问器，
  回写走 `api.rollup_task_cost()` 与任务收口时的 `cost_input` / `cost_cache` / `cost_output` / `cost_total`。
  `deepseek_billing.py` 已退役为占位文件，**不要再引用**。
- **无报告端点**：任务详情报告端点已下线，`urls.py` 不再注册 `report` 路由；报告读取走
  `report_generator` 台账与 `ai_assistant` 的报告通道。
- **失败报告**：`failed` 且已进入执行（有事件记录）的任务必须留一份 HTML 报告，定位写入
  `Task.result` 的 `report_run` / `report_name`，任务清单与报告台账按该定位展示；
  `cancelled` 与 `interrupted` 不产报告；起跑前失败（无事件记录）只写失败原因。
- **创建人**：任务行下发 `created_by`（提交人用户 id，工作流提交时写入）与 `created_by_name`
  （读取时按 id 批量解析出的账号名）。解析不到时为空串，展示层显示「—」；不落库、不做迁移，
  账号改名后历史行跟随当前账号名。
- **失败收口用量**：`failed` 收口与成功收口一样，把本次运行已结束的模型调用写入逐次账
  （`source=task`、执行 ID 为任务号），并按执行 ID 回写任务的 token 与费用列；用量取整次运行
  的累计值覆盖写入，重复收口不翻倍。逐次账不可写时终态仍落库，费用可随后补汇总。
  `cancelled` 与 `interrupted` 不走本条，按各自既有口径处理。

## 红线

| 只做 | 禁止 |
|------|------|
| 任务域写操作经 `api.py` | 在 view/service 直写 ORM 绕过 `api.py` |
| 读 `ai_assistant.models.AssistantRelease` 与经 `ai_assistant.api` | import `ai_assistant` 的 views/service 内部实现 |
| 表名 `task_*`、索引/约束沿用旧名 | 新建第二套任务表或复制旧表数据 |

## 依赖方向

- `task_list` → `ai_assistant`：只读 `AssistantRelease` Model、经 `ai_assistant.api` 取智能体。
  （`AIAgent` / `filter_agents_for_user` / `resolve_assistant_name` 均已不存在。）
- `ai_assistant` → `task_list`：禁止。
- `dashboard` / `report_generator` → `task_list`：只读 Model 或 `task_list.case_identity` 纯函数，
  禁止 import views/service。（`task_reports.py` 已随 rework-test-report-inventory 退役。）

## 关单附加项

```
[ ] python manage.py check
[ ] makemigrations --check
[ ] python -m pytest -c tests/pytest.ini tests/task/api/test_task_*.py tests/task/integration/test_task_failure_report.py
[ ] 旧 /api/ai/tasks/*、/api/ai/agent-tasks/* 返回 404
[ ] 迁移正向/反向均通过，五张表行数一致
```

全局关单清单见 `backend/AGENTS.md` §3。
