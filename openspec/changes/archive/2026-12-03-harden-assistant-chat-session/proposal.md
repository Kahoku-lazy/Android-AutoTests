## Why

会话台原型对应的现有会话链路存在四个会让「停止 / 多窗口」失真的问题：会话没有按用户隔离，任何人拿到 `thread_id` 就能读写别人的对话并继承创建者身份；取消令牌一次置位后不会复位，取消过一次的会话之后每一句都会被立刻取消；取消或异常结束的轮次报告已落盘却没有 `report_id`，日志列表看不到；发送接口的「运行中」检查不是原子的，同一会话可能并发跑两轮。先修这四条，再谈会话台页面改版。

## What Changes

- **BREAKING** 会话按用户隔离：`GET /api/ai/assistants/{id}/threads/` 只返回当前用户的线程；线程详情、发送、改名、取消、删除、附件上传/删除、日志列表统一校验 `thread.user_id`。非本人一律 404，不再借用创建者的 `snapshot.user_id` 执行。
- 取消令牌生命周期修复：每轮发送前复位取消令牌；取消请求即使发生在 Agent 建立前也生效；取消后同一会话可以继续发送；删除线程时释放 Agent/令牌/Observer 缓存。
- 取消/异常轮次保留报告：`finish_message` 在 `cancelled` / `interrupted` 时也写入本轮 `report_id`，日志列表能看到该轮。
- 发送原子占位：同一线程只允许一个 `running` 轮次；并发发送返回 409，不再起第二轮。
- 补对应单元/接口测试：跨用户 404、取消后重发、取消轮报告可见、并发发送只成功一次。

不在本次范围：关闭状态（`closed_at`）、周期清扫、前端轮询竞态、多实例取消路由、会话台页面改版。这些留给后续变更。

## 关联文档

无 PRD 编号：本次由会话台原型的代码复查直接触发，属于后端安全与一致性修复，不新增产品需求。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `ai-assistant-test-chat`: 增加会话归属与身份约束、取消后可继续、发送原子占位三条行为；调整「取消只停当前栏」的边界。
- `assistant-thread-log`: 取消/异常结束的轮次也必须能从对话栏日志列表看到，不允许只落盘不登记。

## Impact

- 后端：`backend/apps/ai_assistant/models.py`（如加迁移）、`services/assistant_threads.py`、`views_drf.py`、`api.py`、`serializers.py`（如需要）。
- 引擎：`engines/backend_bridge/agents/thread_run.py`（令牌复位 / `drop_thread` 调用）。
- 测试：`tests/ai_assistant/api/test_assistant_threads.py`、`test_assistant_thread_logs.py`、`test_assistant_thread_attachments.py`，新增取消/并发/越权用例。
- 前端：不改；现有对话页仍按原接口工作，只是跨用户请求会变成 404、取消后可以继续发。
- 数据：存量线程 `user_id` 已存在；无新增字段时不需要迁移。如果为空的历史线程，按「仅助手作者可见」兼容。
