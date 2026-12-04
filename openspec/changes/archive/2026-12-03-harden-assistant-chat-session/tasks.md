## 1. 基线与越权测试

- [x] 1.1 在 `tests/ai_assistant/api/test_assistant_threads.py` 增加跨用户用例：A 创建线程，B 请求列表、详情、发送、改名、取消、删除，断言 404 且状态不变；运行 `python -m pytest -c tests/pytest.ini tests/ai_assistant/api/test_assistant_threads.py -q`，确认新增用例先失败。
- [x] 1.2 在 `tests/ai_assistant/api/test_assistant_thread_attachments.py` 与 `test_assistant_thread_logs.py` 增加 B 访问 A 线程附件/日志的 404 用例；运行对应文件，确认先失败。

## 2. 会话归属与身份

- [x] 2.1 `services/assistant_threads.list_threads` 增加 `user_id` 过滤；`views_drf.AssistantThreadView.get` 传当前用户；运行列表越权用例通过。
- [x] 2.2 `views_drf._visible_thread` 增加归属校验：`thread.user_id` 为空时仅助手作者可见，其余非本人 404；运行详情/发送/改名/取消/删除越权用例通过。
- [x] 2.3 `send_message` 内再断言调用者为线程归属；历史空归属线程首次发送时把 `snapshot.user_id` 固定为当前用户；运行发送越权用例通过。
- [x] 2.4 附件与日志视图复用同一归属校验；运行 1.2 的两组用例通过。

## 3. 取消令牌生命周期

- [x] 3.1 `send_message` 在占位成功后调用 `thread_cancel_token(thread_id).clear()`；新增「取消后重发」用例，断言第二次发送进入 running 且 token 未置位。
- [x] 3.2 `cancel_thread` 统一设置状态并 `thread_cancel_token(thread_id).cancel()`；新增「Agent 未创建时取消」用例，断言取消后不再启动模型调用。
- [x] 3.3 `delete_thread` 调用 `drop_thread(thread_id)`；新增缓存清理用例（`_AGENTS`/`_CANCELS` 不残留）。
- [x] 3.4 新增「已完成线程上调用取消后仍可发送」用例；运行 `test_assistant_threads.py` 取消相关用例通过。

## 4. 取消/异常轮的报告编号

- [x] 4.1 `_run_turn` 创建 `report_holder` 并传入 `_turn`/`_reply`；`_reply` 在 recorder 创建后写入本轮报告目录名；运行单测断言 holder 有值。
- [x] 4.2 `RunCancelled` 与 `Exception` 分支用 holder 的 `report_id` 调 `finish_message`；新增 monkeypatch 用例，断言取消/异常消息的 `report_id` 非空且日志列表包含该轮。
- [x] 4.3 运行 `tests/ai_assistant/api/test_assistant_thread_logs.py -q`，确认未开始轮次仍不出现占位。

## 5. 发送原子占位

- [x] 5.1 `send_message` 改为事务内条件 UPDATE 占位（`status<>'running'`），失败抛 `ThreadBusyError`；view 捕获返回 409；运行单发用例保持 202。
- [x] 5.2 新增并发用例：同一 `thread_id` 连续两次 `send_message`，断言一次成功一次 `ThreadBusyError`，只产生一条用户消息。
- [x] 5.3 运行 `tests/ai_assistant/api/test_assistant_threads.py -q`，确认原有 409/发送用例通过。

## 6. 门禁与回归

- [x] 6.1 运行 `python manage.py check` 与 `.\.venv\Scripts\python.exe -m ruff check backend/apps/ai_assistant engines/backend_bridge`，无报错。
- [x] 6.2 运行 `python -m pytest -c tests/pytest.ini tests/ai_assistant -q`，全部通过。
- [x] 6.3 运行 `python utils/gen_arch_stats.py --check-boundaries`，确认没有新增跨模块依赖。
- [x] 6.4 更新 `proposal.md` / 任务勾选，运行 `openspec validate harden-assistant-chat-session` 通过。
