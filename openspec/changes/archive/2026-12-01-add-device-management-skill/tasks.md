## 1. 技能资产与清单

- [x] 1.1 新建 `engines/backend_bridge/skills/` 及三类子目录 `platform/`、`admin/`、`general/`，每个类型目录放 README 说明准入与命名；验证：`python -c "import asyncio; from agentscope.skill import LocalSkillLoader; print(asyncio.run(LocalSkillLoader('engines/backend_bridge/skills', scan_subdir=True).list_skills()))"` 正常返回。**已完成**：三类目录与 README 已建，加载器返回 `device-management`。
- [x] 1.2 `platform/device-management/SKILL.md` 补 `tools` 声明（`domain: device_pool`、`preset: all`），正文覆盖六条操作规则；验证：注册表解析出的 `tools` 等于该声明，且正文含「先查看再连接」「用返回的 serial」。
- [x] 1.3 新建 `engines/backend_bridge/skills/registry.py`：扫描技能根、按目录判类型、解析 `tools`、校验声明的域与预设存在、同名去重（平台 → 管理员 → 通用）、坏技能跳过并告警，导出 `list_skills(include_admin: bool)`；验证：`tests/ai_assistant/integration/test_skill_pack_assembly.py` 断言三类各取到一个技能、未知域技能被跳过、同名只留一个。

## 2. 设备工具域

- [x] 2.1 新建 `engines/ae_harness/tools/device_pool/`（`__init__.py` 门面 + `tools.py`：端口协议、`list_devices`、`connect_lan_device`、`disconnect_lan_device`、`activate_device`），只依赖标准库；验证：`python -c "import engines.ae_harness.tools.device_pool"` 成功，`python utils/gen_arch_stats.py --check-boundaries` 通过。
- [x] 2.2 校验与错误口径：IPv4 + 1024–65535 端口、配对端口与配对码必须成对、未知状态返回可读错误、未注入端口返回「设备能力未接入」、后端错误转 `{"status": false, "reason": ...}`；验证：`tests/ai_assistant/integration/test_skill_pack_assembly.py` 对应场景通过。

## 3. 技能包装配

- [x] 3.1 `engines/ae_harness/agents/creator.py` 增加 `skills_or_loaders` 参数，构造 `Toolkit(skills_or_loaders=...)` 传给 `Agent`，工具仍可后挂；验证：同一用例断言技能不在 `get_tool_schemas()`、但出现在技能说明里。
- [x] 3.2 `engines/backend_bridge/agents/card_agent.py` 接收技能名单、`is_admin` 与设备端口：用 registry 过滤后传给 `create_agent`，再按技能 `tools` 声明挂工具并按工具名去重；验证：同一用例断言勾选技能后四个设备工具都在、未勾选时都不在、重复声明只挂一次。
- [x] 3.3 `engines/backend_bridge/agents/thread_run.py` 透传技能名单、`is_admin` 与设备端口；验证：同一用例经 `thread_agent` 装配后技能与工具同时到位。

## 4. 后端接入

- [x] 4.1 `AIAssistant` 增加 `skills` 数组字段、`AIAssistantThread` 增加 `user_id`，生成迁移；验证：`python manage.py check` 与 `python manage.py makemigrations --check --dry-run` 通过。
- [x] 4.2 `api.create_thread(assistant_id, user_id="")`、`views_drf` 传 `request.user_id`、`_snapshot_for` 带 `user_id` 与 `skills`；验证：`tests/ai_assistant/api/test_assistant_threads.py` 断言会话落库带发起人、快照含技能名单。
- [x] 4.3 助手保存时校验技能名存在（未知技能 400 且不改写旧名单）；验证：`tests/ai_assistant/api/test_assistants.py` 新增断言通过。
- [x] 4.4 在 `backend/apps/ai_assistant/services/assistant_threads.py` 构造设备端口适配器（闭包调用 `backend.apps.device_pool.api`），连同 `is_admin = is_assistant_author(thread.user_id)` 一起注入 `thread_agent`；验证：`tests/ai_assistant/integration/` 用例用假 api 断言 `user_id` 透传、`DeviceError` 转失败结果、管理员与非管理员技能列表不同。

## 5. 前端技能多选

- [x] 5.1 `frontend/src/modules/ai-assistant/helpers/editor-form.ts`：`EditorForm` 增加 `skills` 数组，旧数据（无技能字段）为空、顺序稳定；验证：`npm run test` 中 `frontend/tests/ai-assistant/p0/editor-form.spec.ts` 更新后通过。
- [x] 5.2 `AssistantEditor.vue`：增加技能多选，按平台 / 管理员专属 / 通用分组展示，并在技能项下标注「附带 N 个工具」；验证：`npm run typecheck`、`npm run test`、`npm run lint:styles` 通过。
- [x] 5.3 `types.ts` 与 `api/assistants.ts` 的类型对齐；验证：`npm run build` 通过。

## 6. 门禁与验收

- [x] 6.1 后端门禁：`python manage.py check`、`python manage.py makemigrations --check --dry-run`、`ruff check backend/apps/ai_assistant engines/backend_bridge engines/ae_harness/tools/device_pool`、`python -m pytest -c tests/pytest.ini tests/ai_assistant tests/device` 全绿。
- [x] 6.2 前端门禁：`npm run typecheck`、`npm run test`、`npm run build`、`npm run lint:styles` 全绿。
- [x] 6.3 架构边界：`python utils/gen_arch_stats.py --check-boundaries` 通过；确认 `engines/` 未新增 `django.*` / `apps.*` import。
- [ ] 6.4 人工验收（真连设备）：发布一个勾选「设备管理」技能的助手 → 对话问「现在有哪些在线设备」→ 结果与设备管理页一致；给出 `IP:端口`（含配对端口 + 配对码）→ 设备出现在设备管理页；再问「断开它」→ 设备从列表移除。把结果补记在本任务下。
- [ ] 6.5 人工验收（管理员门槛）：用普通用户会话与管理员会话分别查看同一助手的可用技能列表，管理员专属技能及其工具只出现在管理员会话；平台与通用技能两种会话都在。把结果补记在本任务下。
- [x] 6.6 文档同步：新增 `.agents/docs/engines/backend_bridge/backend_bridge_skills.md`（三类目录、`tools` 声明、注册与门槛、失败隔离），并在 `.agents/docs/apps/ai_assistant/ai_assistant_agent_config_and_cards.md` 补「技能名单 + 发起人」；验证：两文 grep `SKILL.md` / `skills` 均命中。
