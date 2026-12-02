## Context

- AgentScope 2.0.12 的技能是「含 `SKILL.md` 的目录」，`Toolkit(skills_or_loaders=[...])` 只在构造期注册；`Agent` 自动把技能名与描述写进提示词，并自动注册名为 `Skill` 的查看器。构造后没有 `add_skill`，但工具可以继续 `add_tool`。
- 技能不可调用：模型读 `SKILL.md` 后必须用已有工具执行。设备动作要真发生，就必须有工具。
- 当前助手只有工具域一种扩展方式：`AIAssistant.tools` + 工具目录 + 运行时挂工具；没有技能字段，也没有技能目录；`AIAssistantThread` 没有发起人。
- 技能资产已落地：`engines/backend_bridge/skills/{platform,admin,general}/`，首个技能 `platform/device-management/SKILL.md`。

## Goals / Non-Goals

**Goals:**

- 技能包：一个技能 = `SKILL.md`（说明）+ `tools` 声明（能力），勾选一个技能即可用。
- 技能与工具集中一处配置：助手只维护技能名单，设备工具不要求单独勾选工具域。
- 设备管理四件事真正可用：查看、搜索、局域网连接（含首次配对）、断开 / 激活。
- 设备可见性沿用设备管理列表；管理员专属技能按会话发起人过滤；坏技能隔离。

**Non-Goals:**

- 不改工具目录、不改多域工具勾选、不动工具选择器的 `kind` 白名单。
- 不改设备管理页 UI 与 `/api/devices/*` 端点契约。
- 不做局域网自动发现（网段扫描 / mDNS）。
- 不做占用锁 / 释放锁工具；连接不改变占用语义。
- 不复活旧的「工具箱 / 自定义 Skill 上传」。

## Decisions

**D1 技能根与类型：目录即类型。**
根目录 `engines/backend_bridge/skills/`，三类子目录 `platform/`、`admin/`、`general/`；技能是 `<类型>/<技能名>/SKILL.md`，技能名 kebab-case 且全局唯一，同名按「平台 → 管理员 → 通用」顺序保留第一个并告警。类型只由父目录决定。
备选：frontmatter 写 `category` —— 与目录可能不一致，否决。

**D2 技能包：`SKILL.md` 用 `tools` 声明能力。**
frontmatter 在 AgentScope 必需的 `name`、`description` 之外增加平台字段：

```yaml
tools:
  - domain: device_pool
    preset: all
```

AgentScope 的加载器只读 `name` / `description`，未知键被忽略；平台注册表自己解析 `tools`，用来挂工具。`preset` 复用工具域既有「全部 / 只读」语义。
备选：单独放 `skill.yaml` —— 多一个文件、两处描述同一技能，否决；把工具写死在代码映射里 —— 新增技能要改代码，否决。

**D3 注册时机：构造期传技能，构造后挂工具。**
`create_agent` 增加 `skills_or_loaders` 参数，内部构造 `Toolkit(skills_or_loaders=...)` 并传给 `Agent`；装配顺序固定为「先技能、后工具」（`bundle.agent.toolkit.add_tool`）。
备选：构造后动态加技能 —— 框架没有该 API。

**D4 发现与过滤：装配时扫描，按名单挑目录。**
`engines/backend_bridge/skills/registry.py` 扫描三类目录，解析 frontmatter 与 `tools`，返回 `name / description / dir / category / tools`；`card_agent` 按助手技能名单 + 管理员门槛过滤后，把选中技能目录逐个传给 `create_agent`。不传整类目录（会把未勾选技能一并注册），不传根目录（`LocalSkillLoader` 默认不扫子目录）。
备选：进程级缓存 —— 改技能文件不生效，先不做。

**D5 工具挂载：技能声明驱动，按工具名去重。**
装配时把每个已选技能的 `tools` 汇总，逐个调工具域的构建函数（`build_device_pool_tools(port)` / 只读版），多个技能声明同一域时按工具名只挂一次。**不经过** `select_tools` 与工具目录，因此不需要改工具目录、多域勾选与 `kind` 白名单；`device_pool` 也不出现在助手的工具域下拉里。
备选：把 `device_pool` 加进工具目录再让用户勾 —— 两套配置、容易配出空技能，否决。

**D6 设备工具域：只做校验与结果包装。**
`engines/ae_harness/tools/device_pool/` 提供四个工具，全部委托给注入的端口；工具自身不碰 adb、不碰数据库。工具统一返回 JSON 文本，失败返回 `{"status": false, "reason": ...}`，不抛异常。
备选：工具直接调 `adb` —— 绕过设备池登记与可见性，并让连接后的设备不出现在设备管理页，否决。

**D7 端口注入：显式传参，不做全局绑定。**
端口是鸭子类型对象，四个方法：`list_devices(user_id, keyword, status)`、`connect_lan(addr, user_id, pair_port, pair_code)`、`disconnect_lan(serial)`、`activate(serial, user_id)`。backend 构造闭包，经 `thread_agent` → `card_agent` → 工具逐层传入。
备选：模块级单例 —— 助手会话是多用户并发的后台线程，会串身份，否决。

**D8 管理员门槛：按会话发起人，判定结果由调用方传入。**
`admin/` 技能只在发起人是管理员时进入候选；管理员口径复用平台既有实现（超管 / 助手作者授权），由 backend 算好布尔值传给 `card_agent`，engines 内不 import `backend.shared.users`。历史会话无发起人按非管理员处理。

**D9 配置与存储：助手只存技能名单。**
`AIAssistant.skills` 保存技能名数组；保存时校验名字都在扫描结果里，未知名字拒绝且不改写旧名单；空数组表示没有技能。工具由技能声明推导，不落库。
备选：把技能声明的工具也存进 `tools` —— 产生两份真相源，技能改了库里的工具还是旧的，否决。

**D10 会话发起人：`AIAssistantThread.user_id`。**
`create_thread` 接收 `request.user_id` 并落库，`_snapshot_for` 带上；运行时用它算 `is_admin`、构造设备端口。历史会话为空串。

**D11 失败隔离：坏技能跳过，装配不中断。**
缺 `SKILL.md`、frontmatter 缺 `name`/`description`、`tools` 声明了不存在的域或预设、读取异常，都只跳过该技能并记告警；其余技能照常注册，助手仍可装配。

## 模块防火墙自检

- 跨 App import：`ai_assistant` 只通过 `backend.apps.device_pool.api` 使用设备池，不 import `manager` / `state_machine` / `models` 内部实现；`device_pool` 不 import `ai_assistant`。
- 写库路径：连接、断开、激活落在 `device_pool/api.py`；`ai_assistant` 只写自己的技能名单与会话发起人。
- 依赖方向：`backend/` →（注入端口）→ `engines/backend_bridge/` → `engines/ae_harness/`；`engines/ae_harness/tools/device_pool/` 只依赖标准库。管理员判定在 backend 完成后以布尔值传入。
- 技能文件：`SKILL.md` 由 AgentScope 的 `LocalSkillLoader` 读取，属于框架技能机制，不是角色系统提示词；角色提示词仍由配置库下发。
- 前端不直连数据库，只经 `/api/ai/assistants/*` 与既有 `/api/devices/*`。
- 未新增自定义异常类；技能校验错误复用既有序列化校验错误。

## 验证计划

1. **资产与清单**：`LocalSkillLoader(...).list_skills()` 返回 `device-management`；注册表解析出 `tools: [{domain: device_pool, preset: all}]`。
2. **装配**：勾选 `device-management` 后，工具集含四个设备函数，可用技能列表含它；不勾选时两者都没有；两个技能声明同一域时工具不重复。
3. **行为**：假端口覆盖关键词（大小写）、状态过滤、未知状态、地址非法、配对成对、连接失败、断开 USB / 使用中、激活使用中。
4. **权限**：用户 A 的会话看不到用户 B 锁定的局域网设备；旧会话无发起人按无用户处理。
5. **门槛**：管理员会话可见 `admin/` 技能及其工具，普通会话不可见；平台与通用技能不受影响。
6. **失败隔离**：`tools` 声明不存在的域 → 该技能被跳过，其余技能与装配正常。
7. **门禁**：`manage.py check`、`makemigrations --check`、`ruff`、`pytest tests/ai_assistant tests/device`、`npm run typecheck/test/build/lint:styles`、`gen_arch_stats --check-boundaries`。
8. **端到端**：对话问「有哪些设备」→ 真实列表；给 `IP:端口`（含配对码）→ 设备管理页出现；说「断开」→ 移除。

## Risks / Trade-offs

- [技能正文写的工具与声明不一致] → 声明是唯一挂载依据；正文只写行为，不写死工具名以外的能力；测试断言 `device-management` 声明了 `device_pool` 且正文提到四个函数。
- [设备工具不出现在工具域下拉，管理员可能找不到] → 编辑器在技能项下直接展示「附带 4 个工具」，让配置面自解释；工具目录保持不变以免破坏既有勾选。
- [连接后不占锁，设备可能被别的任务抢用] → 与设备管理页现状一致；技能正文写明「连接 ≠ 占用」，需要独占时走任务侧。
- [管理员门槛依赖发起人，旧会话没有] → 旧会话按非管理员，只少管理员技能，不阻断对话。
- [每次装配扫描目录] → 目录数量小，成本可接受；先不做缓存，避免技能改动不生效。
- [端口未注入时模型仍能调用工具] → 工具返回可读不可用提示，不抛异常；集成测试覆盖。
