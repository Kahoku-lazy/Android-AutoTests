## Context

当前任务创建入口在工作流卡片的「任务」按钮：`SopWorkflowSection` 打开 `SopRunForm`，表单里选用例/设备后调用 `/api/tasks/submit/`。工作流定义本身没有用例字段，但入口在平台助手页面，容易被理解为「用例属于工作流」。任务清单已经是 `Task` 台账与 `/tasks` 页面，具备接住创建入口的条件。动机见 `proposal.md`。

## Goals / Non-Goals

**Goals:**

- 任务清单成为任务创建的唯一入口，支持选择已发布工作流、按 `kind` 切换输入、提交到现有 `/api/tasks/submit/`。
- 平台助手工作流卡不再创建任务，也不保留任何任务导航；动作行只保留「配置」，草稿态加「发布」。
- 不改 `Task` 表、不改任务执行链、报告与 BUG 后处理。

**Non-Goals:**

- 不实现「把任务派给某个人/某个 Agent/某个队列」的分配语义。
- 不新增任务审批、排期、抢占或并发调度规则。
- 不把用例写进工作流定义，也不改变 `sop` / `goal` / `team` 的版本口径。

## Decisions

### 决策 1：任务创建放在任务清单，而不是继续留在平台助手

任务创建是执行域行为，`Task` 由 `task_list` 拥有；放在任务清单可以让 `ai_assistant` 只保留工作流定义与发布。备选是继续用工作流卡片，但那会让「工作流」节点继续承担执行入口，职责无法收敛，放弃。

### 决策 2：工作流卡不保留任何任务动作或导航

工作流卡的动作行只保留「配置」；草稿态在同一行动作行内加「发布」。MUST NOT 保留任务按钮、任务链接、任务弹窗入口或任务占位块。任务创建入口只在任务清单；工作流卡不再提供 `/tasks` 深链接，避免用户把「工作流」和「本次执行」混在一起。

这样工作流卡只表达“配置/发布”，任务创建完全由任务清单承担；代价是从工作流页发起执行多一步，由任务清单的侧栏入口和空态说明补足发现路径。

### 决策 3：复用 `/api/tasks/submit/`，新增只读工作流选项端点

任务创建继续走既有 `TaskSubmitAPIView`，它已经校验 `workflow_id`、工作流已发布、`sop` 钉版本、设备/用例参数。新增 `GET /api/tasks/workflow-options/` 只返回已发布工作流的 `id`、`name`、`kind`、`orchestration` 与当前发布版本；由 `task_list` 后端通过 `ai_assistant.api.list_sop_workflows()` 读取并过滤，前端不直接依赖平台助手 API。

备选是让任务清单前端直接调用 `/api/ai/sop-workflows/`，但那会把平台助手的权限/草稿语义泄露到任务清单，且前端模块耦合，放弃。

### 决策 4：任务创建弹窗移到 task-list，按工作流种类拆分输入

把 `SopRunForm` 的任务创建职责迁到 `task-list/components/TaskCreateDialog.vue`，`CasePicker` 与 `case-picker` helper 一并迁到 task-list（它是任务输入组件，不是平台助手私有件）。弹窗内先选工作流，再按 `kind` 渲染：

- `ui_automation`：平台用例 / 本地 YAML + 设备；
- `case_authoring` / `requirement_breakdown`：文档材料，不要求设备。

`ai-assistant` 删除 `SopRunForm`、`runSopWorkflow` 与任务弹窗，不再 import task-list 私有组件。

### 决策 5：任务清单展示版本口径，不改变执行语义

创建任务时仍由后端 `_pinned_release_version()` 决定：`sop` 保存 `release_version`，`goal/team` 留空。任务清单只负责把这个差异显示给用户，MUST NOT 在前端重新计算或改写版本。

## 模块防火墙自检

- 跨 App 读：`task_list` 只通过 `ai_assistant.api` 读已发布工作流，通过 `case_manager.api` 读用例；不 import 对方 service/runner。
- 跨 App 写：任务创建只在 `task_list.api.create_task`；不直接写 `AISopWorkflow` 或 `case_manager` 表。
- 前端：task-list 只 import 自己的 `TaskCreateDialog`/`CasePicker`；ai-assistant 不 import task-list 组件或任务 API。
- 仪表盘不参与写操作；不改报告与 BUG 的只读边界。

## Risks / Trade-offs

- [工作流入口多一步] → 任务清单保留侧栏入口与空态说明；不在工作流卡加回任务动作。
- [任务清单弹窗变复杂] → 按 `kind` 拆子表单，`TaskCreateDialog` 只做编排，具体输入复用组件。
- [草稿工作流泄露] → 工作流选项由服务端过滤，提交接口二次校验。
- [用例权限溢出] → 用例列表与编译仍走 `case_manager` 的项目权限，任务清单不自行放权。
- [版本口径误解] → 任务清单显示 `release_version` 或「最新」并给出说明。
- [前端测试选择器变化] → 同步迁移 `SopRunForm`/`CasePicker` 测试，补任务清单创建流程测试。

## Migration Plan

无数据库迁移。发布顺序：

1. 后端新增只读 `/api/tasks/workflow-options/`，保持 `/api/tasks/submit/` 不变；
2. 前端 task-list 增加创建弹窗与入口，迁移 `CasePicker`；
3. 前端 ai-assistant 移除任务弹窗、任务提交 API 与工作流卡任务动作；
4. 清理 `SopRunForm` 旧测试并补新流程测试。

回退：前端回退到工作流卡入口即可；后端新增端点可保留，不影响旧入口；无数据回滚。

## Open Questions

无。
