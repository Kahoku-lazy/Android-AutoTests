## Why

后端质量审计发现同一批已退场能力没有退干净：`AIAgent` 已删表，任务调度仍带着 `agent_id=0`；设备锁接受请求体里的 `user_id`；看板任务查询收了用户却不过滤。死函数、空文件和过期规格让后续改动无法判断哪条路径还有效。

## What Changes

- 设备锁只使用中间件注入的 `request.user_id`。请求体里的 `user_id` MUST 被忽略。
- 看板的任务数、活动流与工作流进度只统计当前用户创建的 `assistant_sop` 任务。账本 token 与费用保持全表，不按用户过滤。
- 任务调度去掉 `agent_id`。提交任务只接受 `workflow_id`，不再接受「请选择智能体」。
- **BREAKING**：`TaskUsageHourly` 与 `task_usage_hourly` 删除。全仓无写入方，费用只走 `usage_ledger`。
- 删除无调用方的任务统计、小时用量写入、第二套计价函数、`get_user_id_from_token` 与空的 `deepseek_billing.py`。
- 任务失败终态只经 `task_list.api.claim_terminal` 落库。`ai_assistant` 视图不再直接调用本 App 的 services。
- 删除无引用的 `AgentStatus`、`ConversationStatus`、`MessageRole`、`SOPStatus`、`MemoryMode`、`ModelProvider`。
- 报告读口保持现状。`report-generator.md` 改为承认 `/api/reports/` 的列表、文档与媒体端点。`legacy_html` 不删。

## 关联文档

无关联 PRD。来源是 2026-12-09 后端代码质量审计。`report-document-rendering` 仍在进行，本变更不改它的报告产物与查看页。

## Capabilities

### New Capabilities

- `device-lock-actor`: 设备锁定的操作者只取登录身份，不取请求体。

### Modified Capabilities

- `dashboard-ai-usage`: 任务数量改为当前用户创建的任务；账本 token 与费用仍为全表。
- `dashboard-activity-timeline`: 活动流只含当前用户创建的工作流任务。
- `dashboard-stats-contract`: 运行中与排队数使用同一用户范围。
- `task-list-module`: 去掉 `AIAgent` 外键与 `TaskUsageHourly`。
- `ai-task-list`: 提交任务不再携带智能体编号。
- `platform-usage-billing`: 明确任务费用不写小时表。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（backend） | `device_pool/views.py`、`dashboard`、`task_list`（api、runner、serializers、models）、`ai_assistant/views_drf.py`、`model_config/services/catalog.py`、`shared/auth/jwt_auth.py`、`models/constants.py` |
| 代码（frontend） | 删除无调用方的 `TaskSubmitPayload` 与 bug 类型里未使用的 `agent_id` |
| API | `POST` 设备锁忽略 body `user_id`；`POST /api/tasks/submit/` 不再接受 `agent_id`；看板数字按创建人收窄 |
| 数据库 | 新增迁移删除 `task_usage_hourly`；不改费用公式 |
| 测试 | 补锁身份与看板隔离的灰盒用例；更新枚举数量契约；现有任务提交、取消、费用汇总保持通过 |
| 文档 | `.agents/rules/backend/module-rules/task-list.md`、`report-generator.md` |
