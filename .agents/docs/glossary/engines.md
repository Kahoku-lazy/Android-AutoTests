# 引擎相关术语约定

> 只用于对齐说法。职责与依赖方向以 [engines/AGENTS.md](../../../engines/AGENTS.md) 为准，跨包边界以 [module-rules](../../rules/engines/module-rules/) 为准。

1. Agent 原语 是 `ae_harness` 提供的创建入口、工具、事件记录、中间件、SOP 抽象和只读检索。它不定义平台角色，不保存提示词，也不保存具体流程。
2. 平台角色 是给后端任务和前台卡片用的智能体，只在 `backend_bridge` 装配。不恢复已退役的 `engines/agents/`。
3. 工具域 是一组同域函数工具及其门面。业务侧经门面取工具，不直接 import 工具实现绑到角色。
4. SOP 是 `ae_harness.workflow` 里的步骤、目标与团队抽象。步骤内容与报告落盘位置由调用方决定；报告以 `agent-report/1` 文档落盘，渲染在平台侧。
5. 验收角色 是 SOP 里只拿勾选范围与只读工具交集的检查角色。它不另写一套验收逻辑。
6. 运行记录 是一次智能体运行的本地事件与报告。`ae_harness` 只写本地记录（JSONL、对齐记录、报告文档、事件副本与媒体），不渲染 HTML；落库、取消和用量入账在 `backend_bridge`，账表仍用 `usage_ledger`。
7. 评测原语 是 `eval` 对 deepeval 的封装：裁判模型、评测方法、`evaluate()` 和官方看板。它不认平台角色，不读业务表，不写数据库。
8. 设备动作 是 `engines.device` 的对外入口，以 `action` 的动作名为准。设备池、锁和任务表在 `backend`，不在设备引擎里。
9. 串口采集 是 `uart_log` 的打开、监听与落盘。`sl_` 表、开关台账和 API 在 `serial_log` 模块。
10. 页面识别 是 `vision` 从截图或界面树里读文字与坐标。它经引擎工具接入，不在 Django View 里直接跑。

## 易混项

| 容易混用 | 正确口径 |
|---|---|
| Agent 原语 与 平台角色 | 原语在 `ae_harness`，角色在 `backend_bridge`。原语层不保存角色、提示词和流程。 |
| 只读检索 与 知识库模块 | `ae_harness.knowledge` 是引擎里的只读检索。知识模块、检索面、评测面和设置属于 `knowledge_search`。 |
| 评测原语 与 评测结果 | `eval` 只算出分数和理由。业务合成在 `backend_bridge/eval/`，落库由调用方负责。 |
| 设备动作 与 设备管理 | `engines.device` 执行动作。设备台账、锁和任务在 `device_pool`。 |
| 串口采集 与 串口日志模块 | `uart_log` 只采集和落盘。查询、开关台账和页面属于 `serial_log`。 |
