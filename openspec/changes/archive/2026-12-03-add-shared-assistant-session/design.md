## Context

见 `proposal.md`。现有 `AIAssistantThread.assistant_id` 与 `snapshot` 固定在首轮；`AIAssistantMessage` 只有 role/content/report_id；`thread_agent` 缓存键是 `thread_id|user_id`；`_run_turn` 只把最后一句用户消息交给 Agent。要做「会话内切助手」，必须把助手与快照下沉到轮次，并在切换时把历史带给新 Agent。

## Goals / Non-Goals

**Goals:**

- 轮次级助手与快照；切助手重建 Agent 并回放历史。
- 会话列表/创建跨助手；发送可指定助手。
- 消息、日志、报告能按轮次助手区分。
- 旧前端不传 `assistant_id` 时行为可用。

**Non-Goals:**

- UI-2 的窗口栏/切换器；流式输出；历史摘要压缩；跨设备实时同步。

## Decisions

### 1. 快照下沉到用户消息

`AIAssistantMessage` 增加 `assistant_id` 与 `snapshot`（仅用户消息使用）。发送时按所选助手取当前发布版写入本轮用户消息；`thread.assistant_id` 更新为最近助手，`thread.snapshot` 保留为兼容/最近值。备选：新建 Turn 表。当前消息量小，先用消息承载，少一张表。

### 2. 每轮最新版 + 旧报告不回填

发送时不复用 `thread.snapshot`，始终 `_snapshot_for(card)`；旧消息里的快照与报告目录保持不动。与旧 spec「首轮冻结」冲突，已在 delta 中改掉。

### 3. 历史回放用原生消息，限最近 40 条

`_run_turn` 读取本轮用户消息之前的消息，构造成 `UserMsg` / `AssistantMsg`；助手名按该消息的 `assistant_id` 查当前显示名，缺失时用 `assistant`。只回放最近 40 条，避免上下文爆炸；更早的暂时丢弃（后续可换摘要）。

### 4. Agent 缓存键包含助手与快照指纹

`thread_agent` 缓存键改为 `thread|user|assistant_id|snapshot_hash`；同一助手同快照复用，切助手或发布新版自然重建。每轮在 `reply_stream` 前把 `agent.state.context` 覆盖成本次历史，保证切回旧助手时也能看到另一助手产生的轮次。

### 5. 会话接口独立

新增 `GET/POST /api/ai/assistant/sessions/`：GET 按用户列全部会话（含最近助手/状态/closed_at），POST 可空助手。旧 `/assistants/{id}/threads/` 保留。发送接口从 body 读可选 `assistant_id`；缺省用 `thread.assistant_id`。旧前端不改也能继续。

### 6. 报告与日志按当轮助手

`_reply` 的日志根目录使用本轮 `assistant_id`；`finish_message` 写入助手消息的 `assistant_id`；`list_thread_logs` 返回 `assistant_id`；报告解析按消息的助手目录找，找不到回落线程助手。

## 模块防火墙自检

- 只改 `backend/apps/ai_assistant/`、`engines/backend_bridge/agents/thread_run.py` 与测试。
- Agent 构造仍经 `thread_agent`/`build_card_agent`，不在 backend 直接建 Agent。
- 不新增跨 App import；不引入新依赖；前端不改。

## Risks / Trade-offs

- [历史回放 token 成本] → 限 40 条；后续摘要。
- [切回旧助手时上下文被覆盖] → 每轮从 DB 重建并覆盖，牺牲进程内增量，换一致性。
- [旧线程快照为空] → 发送时按本轮助手重建；旧报告仍可读。
- [消息表新增 JSON 快照] → 只写用户消息，体量可控；存量回填空值。
