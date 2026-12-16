## Why

用例管理项目卡片标题偏粗且创建后无法修改名称与描述；同时任务清单的平台用例选择器与执行校验对超管权限、不可执行用例的口径不一致，导致超管能看到却无法执行他人用例，用户也可能误选不可执行用例。

## What Changes

- 用例项目卡片标题字重从 800 调整为 600；卡片右上角增加编辑入口，弹窗可修改项目名称与描述，库类型保持创建后不可修改。
- 超级用户可在任务清单中选择并执行所有账号的自动化用例，普通用户仍只能选择并执行自己的自动化用例。
- 平台用例选择器只列出当前用户可执行的自动化用例：必须有执行权且至少包含一个步骤；功能用例与无步骤用例不再出现，避免误选。空自动化项目仍按既有口径保留在项目栏并显示 0 条。
- 任务提交校验同步拒绝不可执行用例，并在超管场景放行他人自动化用例。

## 关联文档

无 PRD 编号：本次来自需求方对用例管理卡片与任务清单用例选择器的直接反馈。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `case-project-sheet`: 新增项目名称与描述可重新编辑要求。
- `frontend-doodle-sketch-card`: 项目卡片标题字重改为 600，新增编辑键且不触发进入。
- `case-sheet-execution`: 平台用例列表与执行校验改为仅可执行自动化用例，并允许超管执行全部账号的自动化用例。
- `sop-run-case-picker`: 选择器只展示可执行用例，隐藏无执行权、功能库与无步骤用例。
- `task-card-sop-form`: 平台用例编译与身份冻结的归属校验补充超管例外与可执行步骤校验。

## Impact

- 后端：`backend/apps/case_manager/api_rows.py`、`backend/apps/task_list/views.py`，以及对应 API/集成测试。
- 前端：`frontend/src/shared/components/SketchCard.vue`、`frontend/src/modules/case-manager/ProjectList.vue`、`frontend/src/modules/case-manager/api.ts`、`frontend/src/modules/case-manager/composables/useProjects.ts`，以及相关单测。
- 无模型迁移，无新路由，无新请求字段。
