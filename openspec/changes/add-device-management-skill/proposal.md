## Why

设备管理页已经具备扫描、局域网连接（含配对）、占用锁与心跳，但这些能力只活在后端 API：AI 助手侧没有任何「设备管理」工具域，助手只能靠提示词里手写的 serial 干活，连设备仍然要人去页面上点。平台目标态写的是「一切皆插件，在 Harness 上扩展工具/技能/知识」，所以需要一个能像 `adb` 域一样按助手勾选、并自带操作规则的设备管理技能。

## What Changes

- 新增工具域 `device_pool`（显示名「设备管理」），预设「全部 / 只读」，包含：
  - `list_devices(keyword, status)`：查看 + 搜索平台设备，沿用设备管理的可见性规则；
  - `connect_lan_device(host, port, pair_port, pair_code)`：局域网连接并登记设备池，保留首次配对的端口 + 配对码；
  - `disconnect_lan_device(serial)`、`activate_device(serial)`：断开局域网设备、设为当前设备。
- 新建技能根目录 `engines/backend_bridge/skills/`，按 AgentScope 官方 Skill 机制落地：每个技能是一个含 `SKILL.md` 的目录，由 `Toolkit(skills_or_loaders=...)` 在创建 Agent 时注册，Agent 自动在提示词里列出技能名与描述并挂载名为 `Skill` 的查看器。
- 技能按类型分三类目录：`platform/`（平台技能）、`admin/`（管理员专属技能）、`general/`（通用技能）；首个技能是 `platform/device-management/SKILL.md`，写清「先查看 → 再连接 → 连接后用 serial」等操作规则。
- 技能与工具分离：AgentScope 明确技能不可直接调用，设备管理技能必须配合 `device_pool` 工具域使用；技能只提供指令，工具仍由工具域提供。
- 助手技能勾选：技能像工具域一样按助手勾选，保存技能名单，运行时只注册选中的技能；管理员专属技能按会话发起人门槛过滤（仅超管 / 助手作者授权）。
- 助手工具勾选由「单域」扩成「多域并存」：编辑器可同时勾选多个域，保存为数组，运行时按数组逐个装配；已勾选的域不再被 `kind` 白名单静默丢弃。
- 助手会话记录发起人：`AIAssistantThread` 补发起人字段，设备类工具按该发起人复用设备管理列表的可见性判定。
- 设备池读写经「端口」注入进入引擎层工具：`engines/` 不 import `django.*` / `apps.*`，具体实现由 `backend/` 在装配时注入。
- 旧的「工具箱 / 自定义 Skill 上传」不复活：该体系已在产品层面下线且做过不可逆删表，本次只做工具域 + 技能说明。

**BREAKING**（规格层面）：`ai-assistant-tool-catalog` 的「单域 + 预设 + 例外」口径改为「多域数组」，且运行时不得静默过滤已勾选域。

## 关联文档

- `PRD-平台总需求` §1.2 第 2 条（让 Agent 具备执行能力：控制手机）、§1.4 第 1 条（USB + WiFi ADB 接入）、§3.3（AI 助手业务流）。
- 无独立子需求编号。

## Capabilities

### New Capabilities

- `device-management-skill`: 设备管理技能的行为边界——工具集（查看、搜索、局域网连接、断开、激活）、`SKILL.md` 提供的操作规则、按会话发起人收窄可见性、局域网配对、以及工具装配必须走注入而非引擎直连后端。
- `assistant-skills`: 平台技能体系——三类技能目录与 `SKILL.md` 契约、按 AgentScope 的 `skills_or_loaders` 注册、按助手勾选技能、管理员专属技能按发起人过滤、坏技能跳过不影响其它技能。

### Modified Capabilities

- `ai-assistant-tool-catalog`: 目录新增设备管理域；一个助手可勾选并保存多个工具域；运行时按勾选数组装配，不得静默丢弃已勾选域。

## Impact

- 引擎：`engines/backend_bridge/skills/`（新增技能根目录与三类目录）、`engines/ae_harness/agents/creator.py`（技能注册入口）、`engines/backend_bridge/agents/{skills,card_agent}.py`、`engines/ae_harness/tools/device_pool/`（新增域与门面）、`engines/ae_harness/tools/catalog.py`、`engines/backend_bridge/agents/tool_selection.py`、`engines/backend_bridge/agents/thread_run.py`。
- 后端：`backend/apps/ai_assistant/{models.py,api.py,services/assistant_threads.py,views_drf.py}`（技能名单、会话发起人、工具与技能装配注入）、`backend/apps/device_pool/api.py`（只读复用，不改写路径）、新增迁移。
- 前端：`frontend/src/modules/ai-assistant/components/AssistantEditor.vue`、`helpers/editor-form.ts`（多域 + 多技能勾选）、`types.ts`。
- 数据：`ai_assistants` 增加技能名单字段；`ai_assistant_threads` 增加发起人字段（可空，旧会话回填为空）。
- 测试：`tests/ai_assistant/**`（工具装配、目录与勾选）、`tests/device/**`（可见性复用）、前端 `frontend/tests/ai-assistant/**`。
