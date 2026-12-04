## 1. 实现

- [x] 1.1 新增 `sweeper.py`，30 秒周期清扫，连接关闭与异常兜底。
- [x] 1.2 `AppConfig.ready` 启动线程；测试环境跳过。
- [x] 1.3 复用现有 `sweep_stale_threads`，不新增迁移。

## 2. 门禁

- [x] 2.1 后端测试 / ruff / format / check 通过。
- [x] 2.2 `openspec validate` 通过。
