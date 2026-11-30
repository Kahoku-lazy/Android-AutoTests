## 1. 模型与迁移

- [ ] 1.1 `AIAssistantThread` 增 `owner_instance`、`heartbeat_at`（含索引）
- [ ] 1.2 `python manage.py makemigrations ai_assistant` + `makemigrations --check`

## 2. 心跳与扫描

- [ ] 2.1 `send_message` 写入 `owner_instance` 与初始 `heartbeat_at`
- [ ] 2.2 轮次线程内起 15 秒心跳计时器，终态即停
- [ ] 2.3 `mark_interrupted_running` 改为 `sweep_stale_running`：按 45 秒阈值判定，幂等
- [ ] 2.4 `api` 暴露 `sweep_stale_threads()`，`apps.ready()` 改调它

## 3. 测试

- [ ] 3.1 心跳新鲜的 `running` 不被扫描（模拟其他实例）
- [ ] 3.2 心跳超时被标中断；空心跳 + `updated_at` 陈旧也被标
- [ ] 3.3 连续两次扫描不改变任何行

## 4. 文档与门禁

- [ ] 4.1 模块文档补心跳与扫描口径；`.agents/docs/apps/self_test_and_checks.md` 若有重启演练章节则同步
- [ ] 4.2 `python -m run check` + `openspec validate --strict`
