## Context

改动落在三段既有结构上，动机见 proposal.md - Why：

- 工具域真相源在 `engines/ae_harness/tools/catalog.py`（`_DOMAINS` 三项：adb / 用例库 / 文档），装配入口是各域的 `build_*_tools()` 门面；选择与过滤在 `engines/backend_bridge/agents/tool_selection.py`。
- 助手侧把勾选存成 `AIAssistant.tools`（`ListField[DictField]`，已是数组，只是一次只写一条），编辑器只取 `tools[0]`（`frontend/src/modules/ai-assistant/helpers/editor-form.ts`）。
- 设备池能力全在 `backend/apps/device_pool/api.py`（`list_devices` 带可见性、`scan_and_register` 带配对、`connect_device`、`disconnect_device`、`activate_device`）；`engines/` 的导入边界是零 `django.*`、零 `apps.*`。
- 助手会话 `AIAssistantThread` 没有发起人字段，`create_thread` 也不接 `request.user_id`，运行时拿不到「当前用户」。
- AgentScope 2.0.12 的技能是一个含 `SKILL.md` 的目录，靠 `Toolkit(skills_or_loaders=[...])` 在构造期注册；`Agent` 自动把技能名与描述写进提示词，并自动注册名为 `Skill` 的查看器。构造后没有 `add_skill`。

约束：`engines/` 不得反向依赖后端；平台角色提示词仍由运营配置库下发（技能不是角色提示词，是 AgentScope 的 md 指令集，允许落盘并被框架读取）；设备写操作必须经设备池 `api.py`。

## Goals / Non-Goals

**Goals:**

- 新增 `device_pool` 工具域，工具实现与平台无关（纯 stdlib）。
- 设备池读写以回调注入，`backend` 装配时按会话发起人绑定。
- 技能以 `engines/backend_bridge/skills/` 下的 `SKILL.md` 形式提供，按助手勾选注册；三类目录分流，管理员专属按发起人过滤。
- 一个助手可同时勾选多个工具域与多个技能，保存与回读顺序稳定；运行时不再静默丢域。

**Non-Goals:**

- 不改设备管理页 UI 与 `/api/devices/*` 端点契约。
- 不复活旧的「工具箱 / 自定义 Skill 上传」体系。
- 不做局域网自动发现（网段扫描 / mDNS）——本期只接受显式地址。
- 不新增「占用锁 / 释放锁」工具；连接与断开不改变占用语义。

## Decisions

**D1 域落点：`engines/ae_harness/tools/device_pool/`，工具函数只做校验与结果包装。**
门面 `build_device_pool_tools(port=None)` 与 `build_device_pool_readonly_tools(port=None)`；四个函数 `list_devices`、`connect_lan_device`、`disconnect_lan_device`、`activate_device` 全部分委托给 `port`，工具自身不碰 adb、不碰数据库。
备选：① 直接 import `backend.apps.device_pool.api` —— 否决，破 engines 导入边界；② 工具直接跑 `adb devices/connect` —— 否决，绕过可见性、登记与占用信息，且连接后的设备不会出现在设备管理页。

**D2 注入形态：显式传参，不做模块级全局绑定。**
`port` 是一个鸭子类型对象，只有四个方法：`list_devices(user_id, keyword, status)`、`connect_lan(addr, user_id, pair_port, pair_code)`、`disconnect_lan(serial)`、`activate(serial, user_id)`。后端在 `_snapshot_for` 之外构造 port（闭包持有 `backend.apps.device_pool.api`），经 `thread_agent(snapshot, device_port=...)` → `build_card_agent(...)` → `select_tools(selections, device_port=...)` 逐层传下去。
备选：模块级 `bind_port()` 单例 —— 否决，助手会话是多用户并发的后台线程，全局态会串身份；`select_tools` 自己构造 port —— 否决，会把后端依赖带进 engines。

**D3 技能走 AgentScope 官方 Skill 机制，落在 `engines/backend_bridge/skills/`。**
每个技能是含 `SKILL.md` 的目录；`Toolkit(skills_or_loaders=[...])` 只在构造时接收技能，创建后没有 `add_skill`，所以必须在 `create_agent` 里传入。框架会自动在提示词里列出技能名与描述，并注册名为 `Skill` 的查看器供模型读取正文；技能本身不可调用，设备动作仍由 `device_pool` 工具域完成。
三类目录：`platform/`（平台技能，任何会话可挂）、`admin/`（管理员专属，按会话发起人过滤）、`general/`（通用技能，任何会话可挂）；类型只由目录决定，`SKILL.md` 不参与类型判定。
备选：把说明做成 Python 常量注入 system prompt —— 否决，那样只是提示词片段，不是 AgentScope 的技能，模型看不到技能列表、也没有查看器；且与「一切皆插件」的目标态不符。

**D4 目录与选择器：目录是唯一白名单，删除 `KIND_DOMAINS` 过滤。**
`catalog.py` 增加 `device_pool` 条目（`all_builder`/`readonly_builder` 用 `port=None` 构建，仅用于列名字与描述）；`select_tools` 改为「目录里有的域都接受」，未知域仍报 `ToolSelectionError`，装配失败按可见错误上抛。
备选：保留 `KIND_DOMAINS` 并对不允许的域报错 —— 会立刻打断现有 `用例库 / 文档` 勾选的助手；而静默过滤正是本次要修的缺陷，故直接以目录为准。

**D5 多域：保存数组，回读全部。**
`EditorForm` 从 `domain/preset/removed` 改成 `selections: ToolSelection[]`；编辑器把「工具域」下拉换成可多选的域列表，每个已选域各自带预设与例外；`toToolSelection` 不再只取第一项。后端 serializer 已经是 `ListField[DictField]`，不需要契约变更。
备选：仍只允许单域，设备管理与 adb 二选一 —— 用户已明确要并存，否决。

**D6 会话发起人：`AIAssistantThread.user_id`，随快照进装配。**
新增字段（`CharField(max_length=64, default="", blank=True)`），`create_thread` 接收 `user_id`，`views_drf` 传 `request.user_id`，`_snapshot_for` 带上 `user_id`。port 的 `user_id` 取自快照；历史会话为空串，按「无用户」走设备池既有可见性判定。
备选：每轮从请求上下文取用户 —— 否决，轮次在后台线程跑，请求对象已不在。

**D7 失败一律转成结构化结果。**
port 适配层把 `DeviceError`（含 `status_code`）转成带 `reason` 的失败结果，工具统一返回 `{"status": false, "reason": ...}` 的 JSON 文本，不抛异常；未注入 port 时返回「设备能力未接入」的可读提示。与 adb 工具「成功/失败都回 JSON」的口径一致。

**D8 技能发现与选择：装配时扫描，按名单挑目录。**
`engines/backend_bridge/skills/registry.py` 构造 `LocalSkillLoader(directory=<skills 根>, scan_subdir=True)`，列出每个技能的 name / description / dir / 类型；再按助手技能名单与管理员门槛过滤，把选中技能目录逐个传给 `skills_or_loaders`。不传整个类型目录——那样会把未勾选的技能一并注册；也不把根目录直接传进去——`LocalSkillLoader` 默认只认根目录自己的 `SKILL.md`。
备选：装配时读取一次并进程级缓存 —— 技能文件改动后不生效，调试成本高；改为每次装配扫描，成本是几次 `os.walk` 加 frontmatter 解析。

**D9 管理员门槛：按会话发起人，判定结果由调用方传入。**
`admin/` 技能只在会话发起人是管理员时进入 loader 列表；管理员判定复用平台既有口径（超管或助手作者授权），由 backend 算好 `is_admin` 布尔传进 `card_agent`，engines 内不 import `backend.shared.users`。历史会话没有发起人时按非管理员处理。
备选：engines 内直接判定 —— 破导入边界；按助手作者判定 —— 助手没有作者字段，需要额外建模与存量回填。

**D10 技能名单落库：`AIAssistant.skills` 数组，与 `tools` 并列。**
技能名单独立于工具勾选保存为技能名数组；保存时校验每个名字都在当前扫描结果里，未知名字拒绝。空数组表示该助手没有技能。
备选：复用 `tools` 字段塞技能 —— 语义混杂，且工具目录与技能目录是两套真相源。

## 模块防火墙自检

- 跨 App import：`ai_assistant` 只通过 `backend.apps.device_pool.api` 使用设备池，未 import `manager` / `state_machine` / `models` 的内部实现（只读 Model 亦不必要）；`device_pool` 不 import `ai_assistant`。
- 写库路径：连接、断开、激活全部落在 `device_pool/api.py`；`ai_assistant` 不直接写 `Device` 表。会话发起人字段由 `ai_assistant` 自己的 `api.create_thread` 写入。
- 依赖方向：`backend/` →（注入 port）→ `engines/backend_bridge/` → `engines/ae_harness/`；`engines/ae_harness/tools/device_pool/` 只依赖标准库，无新增反向依赖。
- 技能文件：`SKILL.md` 由 AgentScope 的 `LocalSkillLoader` 读取，属于框架技能机制，不是角色系统提示词；角色提示词仍由配置库下发，`ae_harness` 不因此新增提示词文件。
- 前端不直连数据库，只经既有 `/api/devices/*` 与 `/api/ai/assistants/*`。
- 未新增自定义异常类；`ToolSelectionError` 与技能校验错误复用既有实现。

## Risks / Trade-offs

- [连接后不占锁，设备可能被别的任务抢用] → 与设备管理页现状一致：连接只保证设备在线并被登记，真正执行仍由任务侧占用；技能正文里明确「连接 ≠ 占用」，后续若需要再单独开变更。
- [删除 kind 白名单后，助手可能挂上不相关工具] → 勾选完全显式，预设仍收敛（只读/全部），且目录每域都有只读档；若日后要按工作流限制，应在保存侧报错而不是运行时静默过滤。
- [技能在构造期注册，构造后无法追加] → 装配顺序固定为「先技能、后工具」，`card_agent` 一次性把技能清单交给 `create_agent`；测试覆盖「技能已注册 + 工具后挂」。
- [管理员技能按发起人过滤，同一助手不同会话能力不同] → 已有会话快照只存助手配置，不存技能清单；过滤在每次装配时按会话发起人重算，因此同一助手的两种会话结果不同是预期行为。
- [port 未注入时模型仍能调用到工具] → 工具返回可读不可用提示而非崩溃；集成测试覆盖「未注入」路径。
- [多域改造影响既有单域助手] → `tools` 仍是数组，旧数据按一条读入；回读/保存顺序稳定，前端单测覆盖旧数据升级。
- [历史会话没有发起人，看到的设备偏少] → 只影响旧会话；新建会话即带上身份，且不阻断对话。
