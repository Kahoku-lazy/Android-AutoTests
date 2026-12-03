# backend-bridge

改这个包时会碰到别的包，代码里看不出的边界：

- 平台使用的智能体只在本目录装配。不 import `engines.ae_harness.assistant`，不恢复 `engines/agents/`，也不直接 `import agentscope`。角色只经 `ae_harness.agents.create_agent`。
- 不写第二套 SOP 循环、步骤格式或验收逻辑。步骤、重试、验收用 `ae_harness.workflow.sop`。验收角色只拿勾选范围与只读工具的交集。
- 事件落库前的绑定、折叠，以及运行取消，只在本目录实现。不在 `ae_harness` 或 `backend` 另立一套。
- 报告只落 `logs/agents/backend_bridge/`。路径常量只定义一处。
- 本目录只返回结构化用量与报告路径。数据库写入、鉴权、HTTP 路由由 `backend` 负责。入账复用 `usage_ledger`，不在引擎侧新建账表。
- 设备序列号必须由平台传入。空串直接报错，不用 `adb devices` 探测。执行前校验发生在任何模型调用之前。
- 技能只放本目录的 `skills/`，不放进 `ae_harness`。`admin/` 只在调用方传入 `is_admin=True` 时注册；本目录不 import Django 来判断管理员。
- `device_pool` 由技能声明持有，不出现在助手的「工具域」下拉。
