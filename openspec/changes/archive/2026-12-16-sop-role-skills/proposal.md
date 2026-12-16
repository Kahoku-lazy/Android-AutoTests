## Why

SOP 任务的执行角色在平台上已经勾选了技能，但工作流运行链路只传递提示词与工具，没有把技能名单带进角色绑定，模型看不到技能，也无法通过技能查看器读取 Govee Home 等具体 APP 的操作注意事项；同时缺少 Govee Home 的专门技能来记录实测确认的模式切换、快照浮层与 DIY 保存完成条件，导致执行角色在容易踩坑的页面反复尝试。

## What Changes

- 新增平台技能 `govee-home`，沉淀 Govee Home / H705F 的实测操作要点：快照绿色浮层可用箭头收起、模式功能格蓝色填充且底部面板随模式整体切换、保存 DIY 后必须等待并确认列表出现新条目。
- SOP 工作流解析的实时兜底路径补齐角色 `skills` 名单（发布版本已冻结该名单，当前解析侧漏传）。
- 角色绑定携带技能名单；任务执行时按任务创建者身份过滤管理员专属技能，并在创建执行/验收角色实例时把技能目录注册到 AgentScope 工具包，让模型看到技能列表并可调用 `Skill` 查看器读取正文。
- SOP 任务的工具仍由角色工具配置与编排类型决定，技能声明的工具不在任务链路自动挂载，保持既有工具域边界（例如 serial_log 不进入任务角色）。

## 关联文档

无关联 PRD 编号：本变更来自 2026-12-15 对 H705F DIY 任务的耗时与重试分析，以及 2026-12-16 真机操作复核，仓库中无对应 PRD 文档。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- `assistant-skills`: 新增 `govee-home` 平台技能及其必须覆盖的操作要点。
- `assistant-release`: 工作流发布版本与任务回放内容明确包含角色技能名单。
- `agent-sop-workflow`: SOP 任务的角色绑定携带技能，并在任务执行时按创建者身份过滤与注册。

## Impact

- 代码：新增 `engines/backend_bridge/skills/platform/govee-home/SKILL.md`；修改 `backend/apps/ai_assistant/services/sop_workflows.py`（实时解析带 skills）、`backend/apps/task_list/task_runner.py`（角色绑定带 skills 与管理员标记）、`engines/backend_bridge/workflow/bound_roles.py`（注册技能到角色工具包）。
- 测试：扩充 `tests/ai_assistant/api/test_workflow_release_binding.py` 与 `tests/ai_assistant/integration/test_skill_pack_assembly.py`，覆盖发布/实时解析带技能、角色绑定带技能、技能注册到工具包。
- 运行配置：本次不改平台数据库里的角色提示词与发布版本；要让新技能对新建 SOP 任务生效，运营侧需在配置页把 `govee-home` 勾入执行侧技能名单并发布新的助手与工作流版本（旧任务仍按原发布版本回放）。
