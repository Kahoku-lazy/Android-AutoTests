## 1. 后端可执行口径与超管执行（P0）

- [x] 1.1 `backend/apps/case_manager/api_rows.py`：`list_automation_projects` 只返回含步骤的自动化用例行，项目本身保留；`_automation_rows` 支持 `include_all` 并拒绝无步骤用例；`automation_case_identity` / `compile_automation_cases` 透传 `include_all`。
- [x] 1.2 `backend/apps/task_list/views.py`：`_platform_milestone` 按 `is_superuser(user_id)` 传入 `include_all`，超管可执行他人自动化用例。
- [x] 1.3 `backend/apps/case_manager/api_projects.py`：项目名称（非空、≤200）与描述（≤500）校验，编辑接口保持库类型不可改。
- [x] 1.4 补后端用例：普通用户看不到/执行不了他人用例；超管可见并可执行他人自动化用例；无步骤用例不可见且提交被拒；项目名称/描述编辑落库且普通用户不能编辑他人项目。

## 2. 前端项目卡片与编辑弹窗（P0）

- [x] 2.1 `frontend/src/shared/components/SketchCard.vue`：标题字重改 600；新增可选编辑键与 `edit` 事件，右上角与删除键并列且不冒泡。
- [x] 2.2 `frontend/src/modules/case-manager/api.ts`、`composables/useProjects.ts`：新增 `updateProject` 调用与 `editProject` 方法。
- [x] 2.3 `frontend/src/modules/case-manager/ProjectList.vue`：卡片开启编辑入口，新增编辑弹窗修改名称与描述，保存后列表同步更新。
- [x] 2.4 补前端单测：SketchCard 编辑键不触发进入、标题字重 600；useProjects 编辑成功与失败分支。

## 3. 验证与收口

- [x] 3.1 后端：`.\.venv\Scripts\python.exe -m pytest -c tests/pytest.ini` 跑相关 case/task 用例，`manage.py check`、ruff 相关路径。
- [x] 3.2 前端：`npm run lint:fonts`、`npm run lint:styles`、`npm run typecheck`、相关 vitest 单测。
- [x] 3.3 文档：同步受影响的 OpenSpec 主规格与模块文档（如有）。
