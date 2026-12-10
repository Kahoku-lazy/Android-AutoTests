## 1. 后端拆分

- [x] 1.1 `apps/task_list/views.py::_submit_assistant_sop`：平台来源按 `case_ids` 顺序逐条编译成 `(里程碑, 一行身份)`，在同一事务里逐条建任务与附件；上传里程碑仍一个任务；响应新增 `task_ids`；验证：本机提交 2 条用例得到 `task_ids=[310, 311]`
- [x] 1.2 校验顺序：先编译完全部用例再开事务，任意一条不合格整批不落库；验证：`case_ids=["case-ok","missing-case"]` 返回 400 且 `Task.objects.count()` 为 0

## 2. 前端

- [x] 2.1 `modules/task-list/api/tasks.ts`：`runSopWorkflow` 返回类型加 `task_ids`
- [x] 2.2 `TaskCreateDialog.vue`：摘要文案改为「每条用例各自一个任务、按勾选顺序排队」；建出多于 1 个任务时提示条数

## 3. 测试

- [x] 3.1 `tests/task/api/test_task_submit_sop.py`：新增「两条用例 → 两个任务、id 递增、各带一条用例的里程碑」（11 passed）
- [x] 3.2 既有单用例、里程碑上传、草稿/未知工作流用例保持通过
- [x] 3.3 前端弹窗用例：摘要文案断言（54 passed）

## 4. 回归

- [x] 4.1 `python -m pytest -c tests/pytest.ini tests/task`：41 passed
- [x] 4.2 `npm run test`（task-list）：54 passed
- [x] 4.3 `python -m run check`：34/34
- [x] 4.4 真实页面链路（本机 HTTP）：提交 2 条用例 → 310 `running`、311 `pending`；3 秒后 310 `failed`（设备离线），311 被拉起；验证后已删除这两条任务
