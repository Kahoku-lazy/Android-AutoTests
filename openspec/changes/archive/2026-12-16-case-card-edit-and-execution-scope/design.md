## Context

项目卡片由共享 `SketchCard` 渲染，标题样式在组件内写为 heavy；项目编辑接口 `PATCH /api/cases/projects/<id>/` 与 `update_project` 已存在，但前端没有调用入口。任务清单的平台用例选择器直接消费 `/api/cases/projects/automation/`；列表按 `created_by` 过滤并对超管放开全部，而真正执行时的 `automation_case_identity` / `compile_automation_cases` 仍只按当前用户校验，且没有检查用例是否含步骤，造成「列表可见但提交失败」和不可执行用例混入列表。

## Goals / Non-Goals

**Goals**

- 卡片标题字重 600，卡片提供独立编辑入口，可编辑名称与描述。
- 超管在列表、选择器与执行校验三层都按「所有账号的自动化用例」放行。
- 平台用例的可见集合与可执行集合使用同一口径：自动化项目、至少一个步骤、有执行权。

**Non-Goals**

- 不改项目库类型、路由、任务提交载荷与执行链。
- 不改任务清单选择器的分组、搜索与分页交互。
- 不提供功能用例的执行通道。

## Decisions

### D1 权限与可执行口径由后端统一判定

在 `backend/apps/case_manager/api_rows.py` 增加共享的自动化行查询口径：`list_automation_projects` 过滤无步骤行；`_automation_rows` 增加 `include_all` 参数，普通用户按 `project__created_by=user_id` 过滤，超管跳过归属过滤，并校验每条用例至少有一个步骤。`automation_case_identity` 与 `compile_automation_cases` 透传 `include_all`，由 `task_list/views.py` 用 `is_superuser` 决定；列表与执行、可见与可执行不再各写一套。

### D2 空项目仍留在选择器项目栏

`list_automation_projects` 仍返回所有自动化项目，只过滤其下无步骤用例；项目本身不删除，匹配既有 `sop-run-case-picker` 的空项目 0 条约定。

### D3 项目编辑复用既有 PATCH 与弹窗

前端新增 `updateProject` API 与 `useProjects().editProject`，卡片编辑键只负责打开弹窗，保存后更新列表项。后端在 `create_project` / `update_project` 统一校验名称非空且不超过 200 字、描述不超过 500 字；库类型继续不可改。普通用户只能编辑自己的项目，超管可编辑任意项目，沿用既有 `include_all` 判定。

### D4 卡片标题半粗与编辑键放共享组件

`SketchCard` 增加可选 `editable` / `editLabel` 与 `edit` 事件，右上角用统一容器并列编辑键与删除键，二者都阻止冒泡；标题字重改为 600。这样项目列表与其他使用方默认行为不变。

## Risks / Trade-offs

- 超管能看到任意项目下的全部可执行自动化用例，选择器列表可能变长；沿用既有项目分组与搜索，无新增分页。
- 无步骤用例被隐藏后，历史脏数据在任务清单不可选；这是需求要求的可见性修正，用例表仍可查看和补步骤。
- 字重从 800 收到 600 会改变所有 `SketchCard` 使用方（项目列表与 DevControls 示例），视觉更轻，但不改变布局。

## Migration Plan

无数据迁移。先改后端口径与测试，再改共享卡片与项目列表前端，最后跑前后端相关门禁与用例。
