## 1. 技能目录与设备管理技能

- [ ] 1.1 新建 `engines/backend_bridge/skills/` 及三类子目录 `platform/`、`admin/`、`general/`，每个类型目录放一份 README 说明准入与命名规则；验证：`python -c "from agentscope.skill import LocalSkillLoader; import asyncio; print(asyncio.run(LocalSkillLoader('engines/backend_bridge/skills', scan_subdir=True).list_skills()))"` 能正常返回列表（空列表也算通过）。
- [ ] 1.2 新建 `platform/device-management/SKILL.md`：frontmatter 含非空 `name: device-management` 与 `description`，正文覆盖「先查看再连接、连接后用返回的 serial、不要重复连接在线设备、配对码只用于首次配对、写操作前确认目标设备、连接不等于占用」；验证：上一条命令返回的技能名包含 `device-management`。
- [ ] 1.3 新建 `engines/backend_bridge/skills/registry.py`：扫描技能根、按目录判类型、按名字去重、坏技能跳过并记告警，导出 `list_skills(include_admin: bool)`；验证：`tests/ai_assistant/integration/` 新增用例断言三类各取到一个技能、缺 `description` 的技能被跳过。

## 2. 设备管理工具域

- [ ] 2.1 新建 `engines/ae_harness/tools/device_pool/`（`__init__.py` 门面 + `tools.py`：port 协议、`list_devices`、`connect_lan_device`、`disconnect_lan_device`、`activate_device`），只依赖标准库；验证：`python -c "import engines.ae_harness.tools.device_pool"` 成功，`python utils/gen_arch_stats.py --check-boundaries` 通过。
- [ ] 2.2 在 `engines/ae_harness/tools/catalog.py` 注册 `device_pool` 域（显示名「设备管理」、all / readonly 预设，只读只含 `list_devices`）；验证：`python -m engines.ae_harness.tools.catalog` 输出含 `device_pool`，且只读集合只有 `list_devices`。
- [ ] 2.3 校验与错误口径：IPv4 + 1024–65535 端口、配对端口与配对码必须成对、未知状态返回可读错误、未注入 port 返回「设备能力未接入」、后端错误转 `{"status": false, "reason": ...}`；验证：`tests/ai_assistant/integration/test_device_skill_assembly.py` 对应场景通过。

## 3. 技能与工具装配

- [ ] 3.1 `engines/ae_harness/agents/creator.py` 增加 `skills_or_loaders` 参数，构造 `Toolkit(skills_or_loaders=...)` 传给 `Agent`，工具仍可后挂；验证：`tests/ai_assistant/integration/test_device_skill_assembly.py` 断言注册技能后 `get_tool_schemas()` 里没有技能名、但可用技能列表含它。
- [ ] 3.2 `engines/backend_bridge/agents/card_agent.py` 接收技能名单与 `is_admin`，用 registry 过滤后传给 `create_agent`；验证：同一用例断言管理员会话可见 `admin/` 技能、普通会话不可见。
- [ ] 3.3 `engines/backend_bridge/agents/tool_selection.py`：`select_tools` 接收 `device_port`，删除 `KIND_DOMAINS` 静默过滤，未知域报 `ToolSelectionError`；验证：同一用例的「目录内域都能装」「未知域报错」场景通过。
- [ ] 3.4 `engines/backend_bridge/agents/thread_run.py` 透传 `device_port` 与技能名单；验证：同一用例经 `thread_agent` 装配后工具与技能同时到位。

## 4. 后端接入

- [ ] 4.1 `AIAssistant` 增加 `skills` 数组字段、`AIAssistantThread` 增加 `user_id`，生成迁移；验证：`python manage.py check` 与 `python manage.py makemigrations --check --dry-run` 通过。
- [ ] 4.2 `api.create_thread(assistant_id, user_id="")`、`views_drf` 传 `request.user_id`、`_snapshot_for` 带 `user_id` 与 `skills`；验证：`tests/ai_assistant/api/test_assistant_threads.py` 断言会话落库带发起人、快照含技能名单。
- [ ] 4.3 助手保存时校验技能名存在（未知技能 400 且不改写旧名单）；验证：`tests/ai_assistant/api/test_assistants.py` 新增断言通过。
- [ ] 4.4 在 `backend/apps/ai_assistant/services/assistant_threads.py` 构造设备端口适配器（闭包调用 `backend.apps.device_pool.api`），连同 `is_admin`（`backend.shared.users.is_assistant_author`）一起注入 `thread_agent`；验证：`tests/ai_assistant/integration/` 用例用假 api 断言 `user_id` 透传、`DeviceError` 转失败结果。

## 5. 前端勾选

- [ ] 5.1 `frontend/src/modules/ai-assistant/helpers/editor-form.ts`：`EditorForm` 改为 `selections` 数组 + `skills` 数组，读旧单域数据、写多域多技能、顺序稳定；验证：`npm run test` 中 `frontend/tests/ai-assistant/p0/editor-form.spec.ts` 更新后通过。
- [ ] 5.2 `AssistantEditor.vue`：工具域多选（每个域各自预设与例外）+ 技能多选（按三类分组展示）；验证：`npm run typecheck`、`npm run test`、`npm run lint:styles` 通过。
- [ ] 5.3 `types.ts` 与 `api/assistants.ts` 的类型对齐；验证：`npm run build` 通过。

## 6. 门禁与验收

- [ ] 6.1 后端门禁：`python manage.py check`、`python manage.py makemigrations --check --dry-run`、`ruff check backend/apps/ai_assistant engines/backend_bridge engines/ae_harness/tools/device_pool`、`python -m pytest -c tests/pytest.ini tests/ai_assistant tests/device` 全绿。
- [ ] 6.2 前端门禁：`npm run typecheck`、`npm run test`、`npm run build`、`npm run lint:styles` 全绿。
- [ ] 6.3 架构边界：`python utils/gen_arch_stats.py --check-boundaries` 通过；确认 `engines/` 未新增 `django.*` / `apps.*` import。
- [ ] 6.4 人工验收：发布一个勾选「设备管理」技能 + `device_pool` 工具域的助手 → 对话问「现在有哪些在线设备」→ 结果与设备管理页一致；给出 `IP:端口`（含配对端口 + 配对码）→ 设备出现在设备管理页；再问「断开它」→ 设备从列表移除。把结果补记在本任务下。
- [ ] 6.5 人工验收（管理员门槛）：用普通用户会话与管理员会话分别查看同一助手的可用技能列表，管理员专属技能只出现在管理员会话；把结果补记在本任务下。
- [ ] 6.6 文档同步：`.agents/docs/apps/ai_assistant/ai_assistant_agent_config_and_cards.md` 补「技能名单 + 发起人」，`.agents/docs/engines/ae_harness_tools/ae_harness_tools_domain_tools.md` 补设备域，新增 `.agents/docs/engines/backend_bridge/backend_bridge_skills.md` 记录三类目录与注册方式；验证：三文 grep `SKILL.md` / `device_pool` 均命中。
