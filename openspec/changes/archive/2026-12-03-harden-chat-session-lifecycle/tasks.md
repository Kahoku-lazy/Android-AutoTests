## 1. 关闭状态

- [x] 1.1 `models.AIAssistantThread` 增加 `closed_at` 可空时间字段，生成迁移，运行 `python manage.py makemigrations --check` 与 `manage.py check` 通过。
- [x] 1.2 `services.close_thread` 实现：运行中先取消，再写 `closed_at`；`views_drf` 增加 close 接口与 URL；接口测试覆盖运行中关闭、保留消息、状态。
- [x] 1.3 `list_threads` 增加 `include_closed`，默认排除已关闭；view 解析查询参数；测试覆盖默认隐藏与显式包含。
- [x] 1.4 按 `thread_id` 读取已关闭对话栏仍返回 200 与历史消息；测试覆盖。

## 2. 删除清理

- [x] 2.1 `delete_thread` 清理报告目录（`ASSISTANT_LOG_ROOT/<assistant>/<thread>`），测试删除后目录不存在。
- [x] 2.2 `_run_turn` 的 `finally` 在线程已删除时再次清理该栏报告目录；集成测试模拟运行中删除后不残留目录。

## 3. 失联判定

- [x] 3.1 新增 `interrupt_if_stale(thread)`，阈值与 `sweep_stale_running` 一致；测试心跳超时标记 `interrupted`、新鲜心跳保持不变、重复调用幂等。
- [x] 3.2 详情 GET 调用该判定并刷新状态；接口测试覆盖返回状态与库内状态一致。

## 4. 门禁

- [x] 4.1 运行 `python manage.py check`、`ruff check`、`ruff format --check`，全部通过。
- [x] 4.2 运行 `pytest -c tests/pytest.ini tests/ai_assistant -q`，全部通过。
- [x] 4.3 运行 `python utils/gen_arch_stats.py --check-boundaries` 与 `openspec validate harden-chat-session-lifecycle`，通过。
