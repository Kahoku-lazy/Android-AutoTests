## Context

当前链路中助手名片已有 `skills` 字段，`_release_payload_for_assistant` 也把 `skills` 写进了发布版本；但 `resolve_workflow` 的实时分支 `_resolve_side` 没有返回 `skills`，SOP 角色绑定 `RoleBinding` 没有技能字段，`build_bound_agent` 创建 `Agent` 时也没有传 `skills_or_loaders`。因此 SOP 任务执行侧即使名片勾选了 `ui-execution`（现状正是如此），任务运行仍看不到任何技能。另一方面，Govee Home 的真实操作要点（快照浮层、模式面板切换、保存后回列表确认）只存在于本次实测记录里，缺少一个平台技能落盘。

约束：

- `engines/**` 不 import `django` / `apps.*`，只能使用 `engines.backend_bridge` 内部模块；工具域边界与 `serial-log-search-tool` 既有约束不得被技能绕过任务工具配置。
- 平台数据库里的角色提示词与发布版本不属于仓库文件；其他变更正在编辑执行侧草稿提示词，本次不写库、不发布工作流版本，避免覆盖。
- 任务创建后按发布版本回放（sop）或读取最新发布/实时配置（goal/team），旧发布版本可能没有 `skills` 字段。

## Goals / Non-Goals

**Goals:**

- 工作流解析（发布版本、实时回落、run_goal/run_team）都能把角色 `skills` 名单带到 `RoleBinding`。
- 创建每个 SOP/goal/team 角色实例时，把任务创建者可见的技能目录注册到 AgentScope `Toolkit`，模型能看到技能列表并可用 `Skill` 查看器读取正文。
- 提供新的 `govee-home` 平台技能，内容与 2026-12-16 真机复核一致。

**Non-Goals:**

- 不修改、不发布数据库中的助手系统提示词与工作流版本（另由运营/其他变更处理）。
- 不调整工具返回结构、轮次上限与按步骤上下文隔离（属后续阶段）。
- 不把技能声明的工具自动挂载到 SOP 任务角色；任务工具仍由 `tools` 配置与 `tools_selection.kind` 白名单决定。
- 不改前端配置页（名片技能勾选已存在）。

## Decisions

**D1 技能名到目录的解析放在 `engines/backend_bridge`，管理员过滤由后端传入布尔值。**

`RoleBinding` 新增 `skills: tuple[str, ...] = ()` 与 `include_admin_skills: bool = False`。`build_bound_agent` 用 `list_skills(include_admin=binding.include_admin_skills)` 把技能名解析成 `SkillSpec.dir` 列表，传给 `create_agent(..., skills_or_loaders=...)`。管理员判定放在 `task_runner`，因为它持有 `task.created_by`，可调用现有 `backend.shared.users.is_assistant_author`；`engines` 不接触用户模型。未注册技能名按现有 card 逻辑忽略，不中断装配。

备选：在 `task_runner` 中解析成目录再传给引擎。这样引擎绑定只需目录，但 `bound_roles` 会绕过后端单一技能注册表规则且新增字符串路径字段；选择由引擎统一经 registry 解析、后端只给布尔权限。

**D2 任务角色只注册技能说明，不因技能声明挂载工具。**

技能声明里的 `tools` 会被平台助手卡片自动挂载（`build_skill_tools`），但 SOP 任务角色有独立的工具域白名单（`KIND_DOMAINS`、只读交集）并受 `serial-log-search-tool` 约束不得挂载日志工具。为避免技能名单扩大任务角色工具面，`build_bound_agent` 只把目录作为 `skills_or_loaders` 传给 `create_agent`，不调用 `build_skill_tools`；角色工具继续由 `_mount` 挂载既有 `tools` 选择结果。`govee-home` 声明 `adb` 全部预设，供平台助手勾选时使用；任务链路因执行角色本身已配置 adb 工具而不缺能力，也不会重复挂载。

**D3 `govee-home` 作为 platform 技能落盘，不声明新工具域。**

文件位于 `engines/backend_bridge/skills/platform/govee-home/SKILL.md`，frontmatter 含 `name`、`description` 与 `tools: adb/all`。正文只写操作要点（快照浮层箭头、模式蓝色填充与底部面板切换、DIY 保存/返回列表完成条件、重复坐标停止），不写提示词角色说明，不新增代码接口。

**D4 字段兼容。**

解析 `_resolve_side` 增加 `"skills": list(card.skills or [])`；发布版本旧数据无 `skills` 时 `_binding` 用 `side.get("skills") or ()` 视为空；`RoleBinding` 新字段都有默认值，既有调用方与旧版本任务不受影响。

## 模块防火墙自检

- 跨 App import：`task_list/task_runner.py` 新增 `backend.shared.users.is_assistant_author`（共享工具，内部再经 `ai_assistant.api` 公开入口），未新增直接跨 App 内部实现 import；`ai_assistant.services.sop_workflows` 只读本 App 模型；`engines/backend_bridge` 只 import `engines.backend_bridge.skills.registry`（同包）与既有 `ae_harness` 能力，不 import Django/apps/device/uart_log/vision。
- 写库：本变更不新增任何数据库写入；不触碰提示词、发布版本或用户表。
- 信封/接口：无 HTTP 接口字段变化；只扩内部工作流解析结果与绑定对象。
- 测试：扩充既有 `tests/ai_assistant/api/test_workflow_release_binding.py` 与 `tests/ai_assistant/integration/test_skill_pack_assembly.py`，按项目测试规则不新增 `tests/**/unit`。

## Risks / Trade-offs

- [任务创建者身份查询可能失败] → `is_assistant_author` 内部捕获类型错误返回 False；取不到管理员资格时只注册平台/通用技能，不阻断任务。
- [旧发布版本无 skills 字段] → 全部按空名单处理，与现有行为一致。
- [执行侧技能名单增大模型上下文] → 本变更只加技能列表条目；`govee-home` 正文短、仅在模型调用 `Skill` 后进入上下文，不自动注入。
- [需要运营侧发布新版本才能生效] → 在 design 与交付说明中明确：数据库当前执行侧草稿提示词正被其他变更编辑，本变更不发布；启用需在名片勾选 `govee-home` 后发布助手与工作流新版本，旧任务仍按旧版本运行。

## Migration Plan

无数据库迁移。部署代码与 `govee-home` 技能文件后：

1. 执行 `python manage.py check`、相关 pytest 与 engines 检查。
2. 运营侧在助手配置页把 `govee-home` 勾入执行侧技能名单，确认执行侧提示词后发布助手与工作流，生成新的工作流版本。
3. 新建 SOP 任务按新版本运行，报告中执行角色的工具 schema 应出现 `Skill`，`Skill` 可读到 `govee-home`。
4. 回滚：恢复代码与技能文件即可；已发布版本不受影响，旧任务仍可运行。
