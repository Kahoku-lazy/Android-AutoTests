## Why

平台助手目前只有「工具域」一种扩展方式：能力要么写成可调用函数，要么靠人工往系统提示词里贴说明，没有可插拔、可复用的技能层。需求方要求把设备管理按 AgentScope 官方 Skill 机制交付，并集中放在 `engines/backend_bridge/skills/`，按平台、管理员专属、通用三类管理，使技能能像工具一样配置给助手。

关键约束：AgentScope 的技能只是 Markdown 指令集，不能直接执行动作。要让 AI 真能查看、搜索、局域网连接设备，技能必须带上自己的工具。因此本次交付「技能包」：`SKILL.md` 负责说明，`tools` 声明负责能力，勾选一个技能就把两者一起装配。

## What Changes

- 新建技能根目录 `engines/backend_bridge/skills/`，下分 `platform/`（平台技能）、`admin/`（管理员专属技能）、`general/`（通用技能）三类；每个技能是含 `SKILL.md` 的目录。
- `SKILL.md` 的 frontmatter 除 AgentScope 必需的 `name`、`description` 外，增加平台扩展字段 `tools`（`domain` + `preset`），声明该技能需要挂载哪些工具域。
- 首个技能 `platform/device-management/`：`SKILL.md` 写设备管理操作规则，并声明 `device_pool` 工具域（预设「全部」）。
- 新增 `device_pool` 工具域（`engines/ae_harness/tools/device_pool/`）：`list_devices(keyword, status)`、`connect_lan_device(host, port, pair_port, pair_code)`、`disconnect_lan_device(serial)`、`activate_device(serial)`；工具只做校验与结果包装，设备池读写经注入的端口完成，`engines/` 不 import `django.*` / `apps.*`。
- 技能注册表 `engines/backend_bridge/skills/registry.py`：扫描三类目录、按目录判类型、解析 `tools`、校验声明的工具域存在、同名技能去重、坏技能跳过并告警。
- 装配：`create_agent` 接收 `skills_or_loaders` 并在构造工具包时注册；`card_agent` 按助手技能名单与管理员门槛挑技能，再挂载技能声明的工具；`thread_run` 透传技能名单、管理员标记与设备端口。
- 按助手配置：`AIAssistant` 增加技能名单字段，编辑器按三类分组多选技能，保存时校验技能名存在；技能声明的工具不要求用户单独勾选。
- 权限：`AIAssistantThread` 增加发起人字段；设备工具按发起人复用设备管理列表的可见性；`admin/` 技能只在管理员发起的会话注册。

**明确不做**：

- 不改工具目录、不改「多域工具勾选」、不动工具选择器的 `kind` 白名单；`device_pool` 由技能持有，不进入助手工具域下拉。
- 不做设备管理页 UI 与 `/api/devices/*` 端点契约的改动。
- 不复活旧的「工具箱 / 自定义 Skill 上传」体系。
- 不做局域网自动发现（网段扫描 / mDNS）、不做占用锁与释放锁工具。

## 关联文档

- `PRD-平台总需求` §1.2 第 2 条（让 Agent 具备执行能力：控制手机）、第 3 条（一切皆插件：扩展工具/技能/知识）、§1.4 第 1 条（USB + WiFi ADB 接入）。
- 无独立子需求编号。

## Capabilities

### New Capabilities

- `assistant-skills`: 技能包体系——三类技能目录与 `SKILL.md` 契约、`tools` 声明与校验、AgentScope 注册与查看器、按助手勾选、管理员专属按发起人过滤、坏技能隔离。
- `device-management-skill`: 设备管理技能的能力边界——查看/搜索、局域网连接（含配对）、断开、激活、按会话发起人收窄可见性、设备池读写经注入而非引擎直连后端。

### Modified Capabilities

- 无。

## Impact

- 引擎：`engines/backend_bridge/skills/`（根目录、三类目录、`registry.py`）、`engines/ae_harness/agents/creator.py`、`engines/backend_bridge/agents/{card_agent,thread_run}.py`、`engines/ae_harness/tools/device_pool/`。
- 后端：`backend/apps/ai_assistant/{models.py,api.py,serializers.py,views_drf.py,services/assistant_threads.py}`（技能名单、会话发起人、端口注入）、`backend/apps/device_pool/api.py`（只读复用）、新增迁移。
- 前端：`frontend/src/modules/ai-assistant/{components/AssistantEditor.vue,helpers/editor-form.ts,types.ts}`（技能多选）。
- 数据：`ai_assistants` 增加技能名单字段；`ai_assistant_threads` 增加发起人字段（可空）。
- 测试：`tests/ai_assistant/**`（技能装配、工具挂载、门槛、保存校验）、`tests/device/**`（可见性复用）、`frontend/tests/ai-assistant/**`。
