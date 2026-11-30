## 1. 快照与元数据

- [x] 1.1 `_snapshot_for` 的 `name` 改 `card.display_name`，新增 `role_name`（`AIRole.name`）
- [x] 1.2 `_dump_meta` 输出 `role_name`
- [x] 1.3 确认 `role_models`、`AgentEventRecorder` 的键仍取实际 Agent 名

## 2. 测试

- [x] 2.1 集成用例断言：新建对话栏的报告角色名 = 名片名，元数据含配置名
- [x] 2.2 断言历史栏（已冻结快照）不被改写

## 3. 文档与门禁

- [x] 3.1 模块文档「对话与快照」补一句命名口径
- [x] 3.2 `python -m run check` + `openspec validate --strict`
