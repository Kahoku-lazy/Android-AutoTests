## Context

现状见 `proposal.md` 与代码事实：`AIAssistantThread.user_id` 已存在但查询从未使用；`_visible_thread` 只校验助手；发送接口先查 `running` 再写库；`CancelToken` 置位后没有复位路径；`finish_message` 在取消/异常分支不传 `report_id`。本次只修这四条，不动页面与会话语义。

约束：

- 现有对话页仍以 `assistant_id + thread_id` 路由工作，接口路径不变，只收紧校验与状态。
- 现有线程可能 `user_id` 为空（历史数据），不能一刀切 404 掉作者自己的线程。
- 测试环境 `queue_turn` 直接返回，取消链路需要直接调用 `_run_turn` 或单测 token 层才能覆盖。

## Goals / Non-Goals

**Goals:**

- 会话严格按当前用户隔离，非本人一律 404；发送不得借用创建者身份。
- 取消只影响当前轮，取消后同一会话可继续发送；取消在 Agent 创建前也生效。
- 取消/异常轮的 `report_id` 进入消息与日志列表。
- 同一线程同时只有一个 running 轮次。

**Non-Goals:**

- 关闭状态（`closed_at`）、周期清扫、多实例取消路由。
- 前端轮询竞态、附件草稿保留、消息分页。
- 会话台页面改版与跨助手共享上下文。

## Decisions

### 1. 归属校验放在 service + view 两层

- `views_drf._visible_thread` 增加 `thread.user_id == request.user_id`；`user_id` 为空时只允许助手作者。
- `list_threads(assistant_id, user_id)` 增加过滤；view 传当前用户。
- `send_message` / `rename_thread` / `cancel_thread` / `delete_thread` 的调用方仍只来自 view，但 service 内再断言一次归属，避免未来新增调用点绕过。
- 备选：只允许助手作者查看全部会话——会重新引入「作者能替用户发」的身份问题，放弃。
- 非本人返回 404 而不是 403：不暴露线程存在性，和现有 `_visible_thread` 语义一致。

### 2. 发送身份只认当前用户

- `send_message` 不读 `thread.snapshot.user_id` 做鉴权；归属校验已保证只有创建者可发。
- 历史空 `user_id` 的线程被作者接手时，首次发送把 `snapshot.user_id` 固定为当前作者；不沿用空值。
- 不改 `is_admin` 的计算方式，只保证进入它的 `user_id` 是当前请求者。

### 3. 取消令牌在发送时复位

- `send_message` 在原子占位成功后调用 `thread_cancel_token(thread_id).clear()`，再 `queue_turn`。
- `cancel_thread` 从 view 移到 service 统一执行：设置线程 `cancelled` + `thread_cancel_token(thread_id).cancel()`；`request_thread_cancel` 保留给已有调用点，但不再依赖它是否存在 token。
- `_run_turn` 启动时仍先检查 `status == running`；如果已 cancelled 直接返回，避免取消后仍起模型调用。
- `delete_thread` 调用 `drop_thread(thread_id)` 释放 Agent/令牌/Observer；取消不 drop，保留 Agent 以便继续聊。
- 备选：每轮重建 Agent。改动大、丢失进程内上下文，先不做。

### 4. 报告编号用可变容器回传

- `_run_turn` 创建 `report_holder = {}`，传给 `_turn` → `_reply`。
- `_reply` 在创建 `AgentEventRecorder` 后写入 `report_holder["report_id"] = record.html_path.parent.name`（或 recorder 的目录名）。
- `RunCancelled` / `Exception` 分支用 `report_holder.get("report_id", "")` 调 `finish_message`。
- 成功路径保持现有返回值；不改变 `_reply` 的签名语义，只多一个可选参数。
- 备选：从日志目录按时间倒序猜最近一轮——并发下会猜错，放弃。

### 5. 原子占位用条件 UPDATE

- `send_message` 在 `transaction.atomic()` 内执行：
  ```text
  UPDATE ai_assistant_threads
     SET status='running', owner_instance=?, heartbeat_at=?
   WHERE id=? AND status<>'running'
  ```
  受影响行数为 0 → 抛 `ThreadBusyError`（`ValueError` 子类），view 返回 409。
- 占位成功后再写用户消息、`snapshot`、`updated_at`；`queue_turn` 放在事务提交后。
- 备选：`select_for_update`。SQLite 开发环境会退化为无锁，条件 UPDATE 在两个库上都能保证只有一个赢家。
- 失败回滚：事务内异常回滚 status；`queue_turn` 不在事务内，避免线程在提交前启动。

### 6. 测试策略

- `queue_turn` 在测试里不启动线程，因此：
  - 取消令牌：直接调用 `thread_cancel_token(thread_id)`、`cancel_thread`、`send_message`，断言 token 状态与线程状态；不依赖真实模型。
  - 报告编号：monkeypatch `run_in_loop` 抛 `RunCancelled`，直接调用 `_run_turn`，断言 `finish_message` 写入的 `report_id` 非空。
  - 并发发送：两个 `send_message` 调用（或两个 API 请求）断言一个成功一个 `ThreadBusyError`；只产生一条用户消息。
  - 越权：A/B 两个用户 + 已发布助手，覆盖列表、详情、发送、改名、取消、删除、附件、日志。

## 模块防火墙自检

- 只改 `backend/apps/ai_assistant/` 与 `engines/backend_bridge/agents/thread_run.py`；引擎侧只经 `thread_run` 的公开函数调用，不反向依赖 `backend.*`。
- 写库仍收敛在 `backend/apps/ai_assistant/services/`，view 只分发。
- 不新增跨 App import；不引入新依赖；前端不改。
- 不加自定义异常类以外的抽象；`ThreadBusyError` 放在本 App service 内，不跨模块。

## Risks / Trade-offs

- [条件 UPDATE 在 SQLite 下与 MySQL 行为差异] → 两个库都支持条件更新；测试用 SQLite，生产 MySQL，语义只看受影响行数。
- [占位成功后写消息失败] → 用 `transaction.atomic` 包住占位与消息写入，异常回滚 status；`queue_turn` 在提交后。
- [取消后 drop 会丢进程内上下文] → 取消不 drop，只在删除时 drop；取消通过 clear 复位。
- [历史空 user_id 线程被作者接手] → 首次发送固定当前作者；普通用户仍 404。
- [测试环境不启动真实轮次] → 用 token/service 级测试 + monkeypatch `_run_turn`；不依赖模型。

## Migration Plan

- 无表结构变更，不需要迁移。
- 上线后：跨用户线程请求立即 404；取消后的线程可继续发；取消/失败轮在日志列表出现。
- 回滚：按文件回退本次改动；无数据迁移。

## Open Questions

无。
