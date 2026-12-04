## 1. 数据模型

- [x] 1.1 `AIAssistantMessage` 增加 `assistant_id`、`snapshot`；生成迁移；`manage.py makemigrations --check` 与 `check` 通过。
- [x] 1.2 `message_rows` / `list_thread_logs` 返回 `assistant_id`；测试断言两条消息分别带 A、B。

## 2. 发送与快照

- [x] 2.1 `send_message` 接受可选 `assistant_id`，按该助手当前发布版取快照并写入本轮用户消息；更新线程最近助手；测试切助手后快照为 B。
- [x] 2.2 发送接口从 body 读取 `assistant_id`，缺省用线程当前助手；旧请求不传也能发送。
- [x] 2.3 旧消息/旧报告不被新发布回填；测试发布新版本后旧消息快照不变、新轮用新版本。

## 3. 历史回放与 Agent

- [x] 3.1 `_run_turn` 读取本轮之前的消息，构造历史传给 `_turn`；限 40 条。
- [x] 3.2 `thread_agent` 缓存键包含助手与快照指纹；每轮把 `agent.state.context` 覆盖为本次历史；测试切 A→B→A 时历史都包含全部轮次。
- [x] 3.3 报告目录使用本轮助手；日志解析按消息助手查找，找不到回落线程助手。

## 4. 会话接口

- [x] 4.1 新增 `GET/POST /api/ai/assistant/sessions/`：按用户列会话、创建可空助手；测试列表跨助手只有一条、非本人不可见。
- [x] 4.2 旧 `/assistants/{id}/threads/` 与附件/日志/关闭接口保持工作。

## 5. 门禁

- [x] 5.1 `manage.py check`、`makemigrations --check`、`ruff check`/`format` 通过。
- [x] 5.2 `pytest tests/ai_assistant -q` 全部通过。
- [x] 5.3 `gen_arch_stats.py --check-boundaries`、`openspec validate add-shared-assistant-session` 通过。
