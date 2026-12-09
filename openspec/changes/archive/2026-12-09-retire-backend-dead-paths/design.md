## Context

见 proposal.md 的 Why。现行代码已经把执行入口从 `AIAgent` 换成已发布工作流，但调度函数仍接收写死的 `agent_id=0`。`TaskUsageHourly` 只剩模型与一个无调用方的写入函数，费用实际走 `usage_ledger`。设备锁和看板是两处仍会改变用户可见结果的缺口。

## Goals / Non-Goals

**Goals:**

- 锁定操作者与看板任务范围有可观察、可测试的行为。
- 删除后全仓不再出现 `agent_id=0` 的调度、小时用量写入和第二套计价。
- 跨 App 写操作仍从对方 `api.py` 进入。

**Non-Goals:**

- 不重写 `device_pool/manager.py` 的状态机，不把 21 处 ORM 再包一层。
- 不合并 6 个 `_user_id`，不批量收窄 58 处 `except Exception`。
- 不合并两套 `revoke_session`。存储留在 `accounts.api`，令牌解析留在 `shared.auth`。
- 不删除 `legacy_html`，不改报告产物。进行中的 `report-document-rendering` 继续拥有报告查看行为。
- 不改 WebSocket 空路由。`backend/AGENTS.md` 明确它为 ASGI 装配保留。
- 不改计价公式、汇率和小数精度。

## Decisions

### 1. 身份只取中间件

`lock_device` 改为 `getattr(request, "user_id", "")`。body 里的 `user_id` 不读取。未登录仍由 JWT 中间件返回 401，视图不再补第二套身份来源。

备选是校验 body 与登录身份一致后拒绝。拒绝会把以前「伪造但成功」变成 400，前端没有这个字段，没有兼容价值。忽略更小。

### 2. 看板任务按创建人，账本保持全表

`dashboard.ai_usage._task_qs` 改为 `created_by=str(user_id)`，空用户继续返回空集。`views.py` 不再 import 这个下划线函数，改为调用 `task_list.api.task_stats` 时传入已过滤的查询集，或由 `task_list.api` 提供按创建人统计的公开入口。活动流与工作流进度复用同一查询。

`_ledger_qs()` 保持 `ModelUsage.objects.all()`。`dashboard-ai-usage` 规格写明 token 与费用是平台合计，本次只收窄任务数量。

备选是账本也按用户过滤。那会改变费用卡的平台口径，属于钱的口径，不在本次。

### 3. 调度参数直接删除

`spawn_task_thread`、`run_task_async`、`schedule_cancel_release`、`_force_release_device`、`_record_cancel_timeout` 去掉 `agent_id`。取消超时日志只保留 `task_id`。`dispatch_device` 与 `dispatch_case_authoring` 的调用改为一个参数。

`TaskSubmitInputSerializer` 删除 `agent_id` 字段与「请选择智能体」校验。缺 `workflow_id` 时由视图现有的「请从工作流提交任务」拒绝。前端删除无调用方的 `TaskSubmitPayload`，以及 bug 类型里模板未使用的 `agent_id`。响应里若仍返回历史 `agent_id`，本次不新增该字段。

### 4. 小时表用迁移删除

删除 `add_usage_hourly`、`TaskUsageHourly` 模型，并新增迁移删除 `task_usage_hourly`。迁移只删表，不迁移数据到账本：该表没有当前写入方，账本已是费用真相源。回退用反向迁移建回空表，不承诺恢复旧行。

同步删除 `task_stats_by_agent`、`assistant_names_by_agent` 及其 `__all__` 导出。

### 5. 终态只留一个写入口

`task_runner.py` 异常分支的 `task.save()` 改为 `api.claim_terminal`，状态、结果与结束时间仍由 api 写入。`_price_call_costs` 与 `_price_costs` 删除。任务计价继续调用 `usage_ledger.api`，runner 不再 import `usage_ledger.pricing`。

`ai_assistant/views_drf.py` 对 `services.log_ticket` 与 `services.assistant_attachments` 的直接调用，改为 `ai_assistant.api` 上同语义的公开函数。函数体可以继续留在 services，本 App 内部不算跨 App。

`model_config.services.catalog` 的三个查询改成下划线私有函数。外部只从 `model_config.api` 取 DTO。

### 6. 枚举按引用删除

删除 `AgentStatus`、`ConversationStatus`、`MessageRole`、`SOPStatus`、`MemoryMode`、`ModelProvider`，并从 `ALL_STATUS_ENUMS` 去掉对应项。`tests/arch/unit/test_ssot_enum_strenum.py` 的 `MIN_DISCOVERED_ENUMS` 改为删除后的实际数量。保留 `DeviceStatus`、`LockStatus`、`TaskStatus`、`TaskKind`、`BugStatus`、`BugCategory`、`ConnectionType`、`LockReleaseReason`。

### 7. 报告只改规则

`.agents/rules/backend/module-rules/report-generator.md` 改为：`/api/reports/`、文档与媒体端点是报告读口；旧 csv/md 与已删模型不恢复。`report_generator/models.py` 的空文件保留，Django App 需要它。`task-list.md` 删除「`deepseek_billing.py` 已退役」这种指向空文件的句子，改成「该文件不存在，费用走账本」。

## 模块防火墙自检

- 跨 App import：看板只调用 `task_list.api` 与只读 Model；runner 只调用 `usage_ledger.api`。删除 runner 对 `usage_ledger.pricing` 的 import。
- 不新增对其他 App 的 service、runner、consumer、state_machine import。`device_pool.manager` 仍只被本 App 的 `api.py` 使用。
- 设备锁、任务终态、用量入账的写操作分别留在 `device_pool.api`、`task_list.api`、`usage_ledger.api`。
- 前端不直连数据库。仪表盘仍只读。
- 本次不放宽依赖方向。`case_identity` 的既有只读引用保持，不新增。

## Risks / Trade-offs

- [看板任务数变少] → 规格明确改为创建人口径；账本费用不变，避免把平台费用误改成个人费用。
- [删表不可逆] → 先确认无写入方与无测试引用，迁移可反向建空表；不迁移旧行。
- [终态改走 `claim_terminal` 改变失败分支] → 用现有任务失败报告测试核对状态、结果与费用仍一致。
- [枚举契约数量变化] → 同一提交改测试阈值，不留一个会误报的下限。

## Migration Plan

1. 先改锁与看板，补灰盒断言。
2. 再删调度参数、死函数和前端死类型。
3. 生成并检查删除 `task_usage_hourly` 的迁移。
4. 收口 runner 终态、assistant 视图与 catalog 可见性。
5. 最后删枚举并改模块规则。

回退按相反顺序。已执行删表迁移时，反向迁移只恢复空表。

## Open Questions

无。报告查看页的后续收口留在 `report-document-rendering`，不在本变更决定。
