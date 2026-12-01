## 1. 现状确认与接口

- [x] 1.1 盘点 `SopRunForm`、`CasePicker`、`runSopWorkflow`、`SopWorkflowSection` 与 `AssistantCard` 的任务入口引用，确认后端 `TaskSubmitAPIView` 已覆盖 `workflow_id`、`case_source`、`case_ids`、`device_serial`、`material`；记录无需新表的结论。验证：引用清单与接口字段对照。
- [x] 1.2 在 `task_list.api` 新增只读 `list_published_workflow_options()`，通过 `ai_assistant.api.list_sop_workflows()` 过滤 `release_state="published"`，返回 `id/name/kind/orchestration/release_version`。验证：草稿不出现，已发布出现，接口单测通过。
- [x] 1.3 新增 `GET /api/tasks/workflow-options/` 视图与路由，要求登录；响应保持 `{status, data}`。验证：匿名 401、登录 200、只返回已发布工作流。

## 2. 任务清单创建入口

- [x] 2.1 把 `CasePicker.vue` 与 `helpers/case-picker.ts` 迁入 `frontend/src/modules/task-list/`，更新引用；`ai-assistant` 不再 import 任务用例选择组件。验证：`npm test`、`npm run build`、`vue-tsc` 通过。
- [x] 2.2 新建 `TaskCreateDialog.vue`：先选已发布工作流，按 `kind` 切换输入（UI 自动化用例/YAML + 设备；材料类上传文档），提交到 `/api/tasks/submit/`。验证：组件测试覆盖两种 `kind` 与缺设备拒绝。
- [x] 2.3 在 `TaskBoard` 增加「新建任务」按钮并接入弹窗。验证：打开弹窗、选择工作流、提交后列表刷新。
- [x] 2.4 任务创建成功后显示 `release_version` 或「最新」：`sop` 显示钉住版本，`goal/team` 显示最新口径。验证：对应任务行断言。
- [x] 2.5 把 `runSopWorkflow` 从 `ai-assistant/api/assistants.ts` 迁到 `task-list/api/tasks.ts`，删除旧导出。验证：`vue-tsc` 与前端测试无缺失引用。

## 3. 平台助手入口收敛

- [x] 3.1 `SopWorkflowSection` 删除 `SopRunForm` 弹窗与提交逻辑，不再 import 任务表或 `runSopWorkflow`。验证：`ai-assistant` 内无任务提交引用。
- [x] 3.2 删除工作流卡的「任务」动作、任务事件与任务导航：已发布只保留「配置」，草稿为「配置」「发布」。验证：组件测试断言无任务按钮/链接、无请求。
- [x] 3.3 更新 `AssistantCard`/`SopWorkflowCard` 动作行与渐变样式：工作流卡「配置」蓝色、草稿「发布」青绿；不再渲染任务键或任务占位块。验证：卡片测试与 `npm run lint:styles` 通过。
- [x] 3.4 删除 `SopRunForm.vue` 及其旧测试，清理无用类型/常量/API。验证：`grep` 无 `SopRunForm` 引用，`npm test` 通过。

## 4. 后端校验与版本

- [x] 4.1 保持 `TaskSubmitAPIView` 的服务端校验：草稿工作流 400、未选设备 400、材料类不要求设备。验证：`tests/task` 相关用例通过。
- [x] 4.2 保持 `_pinned_release_version`：`sop` 写入 `release_version`，`goal/team` 留空；新增/调整任务清单创建用例断言。验证：任务落库字段正确。

## 5. 测试与文档

- [x] 5.1 前端测试：任务清单新建任务（两种 kind、空工作流）、工作流卡无任务按钮/链接、旧入口不存在。验证：`npm test` 全绿。
- [x] 5.2 后端测试：工作流选项只列已发布、匿名 401、提交草稿 400、版本口径。验证：`python -m pytest -c tests/pytest.ini tests/task -q`。
- [x] 5.3 更新 `.agents/docs/apps/task_list/`、`.agents/docs/apps/ai_assistant/`、`.agents/docs/frontend/ai_assistant/`、`.agents/docs/frontend/task_list/` 的入口与动作说明。验证：索引链接可解析，描述无旧「工作流任务按钮」。
- [x] 5.4 重新生成 OpenAPI，确认 `/api/tasks/workflow-options/` 出现且旧入口 API 未变。验证：`python manage.py spectacular --file openspec/openapi.yaml --validate --fail-on-warn`。
- [x] 5.5 人工验收：平台助手工作流卡无任务按钮/链接/弹窗；任务清单新建任务可选工作流/用例/设备；提交后任务出现在 `/tasks`；草稿工作流不可选。

## 6. 关单验证

- [x] 6.1 后端门禁：`python manage.py check`、`makemigrations --check`、`ruff check`、相关 pytest 全绿。
- [x] 6.2 前端门禁：`npm test`、`npm run build`、`npm run lint:styles`、`vue-tsc` 通过。
- [x] 6.3 边界检查：`python utils/gen_arch_stats.py --check-boundaries` 与 `python -m utils.linting` 零新增违规。
- [x] 6.4 `python -m run check` 阻塞项全绿。
