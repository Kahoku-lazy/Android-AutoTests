## Why

现在勾选多条平台用例提交，后端把它们编译成**一份**里程碑、建成**一个**任务；用例之间没有边界，失败只记在同一个任务里，重跑也只能整批重跑。

实际使用是按用例逐步走设备：勾了「用户登录」「用户登出」就该先登录、跑完再登出，两次执行各有自己的状态、耗时与报告。

## What Changes

- 平台用例来源下，**每条勾选的用例各自建一个任务**，按勾选顺序创建（任务 id 递增），各自带一份只含该条用例的里程碑配置附件。
- 任务按设备排队：同设备任务已经在做 FIFO 串行（`dispatch_device` 选中该设备最早一条 `pending`，前序收尾后拉起下一条），本次不改调度，只保证一次提交落地的那批任务按顺序进入队列。
- 提交响应在保留 `id`（第一个任务）的同时新增 `task_ids`，前端据此提示「已创建 N 个任务，按选择顺序排队执行」。
- 弹窗摘要文案改为按用例成任务、排队执行的口径。

## 关联文档

依据：`openspec/specs/ai-task-device-dispatch/spec.md`（同设备 FIFO、前序收尾后拉起排队任务，本次不新增调度语义）；`openspec/specs/task-card-sop-form/spec.md`（平台用例物化、用例身份冻结）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `task-card-sop-form`：平台用例由「整批编译成一份里程碑/一个任务」改为「每条用例各一份里程碑、各一个任务」；用例身份由每个任务冻结自己那一行。
- `task-list-module`：任务创建按种类切换输入里，UI 自动化一项写明每条用例各成一个任务、按勾选顺序排队。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（backend） | `apps/task_list/views.py`：平台来源按用例循环建任务，响应加 `task_ids` |
| 代码（frontend） | `modules/task-list/api/tasks.ts`（返回类型）、`components/TaskCreateDialog.vue`（摘要文案 + 建任务条数提示） |
| API | `POST /api/tasks/submit/` 响应新增 `task_ids`；请求字段与语义不变 |
| DB | 无迁移。同一次提交产生多行 `Task`，各带自己的配置附件与用例身份 |
| 测试 | `tests/task/api/test_task_submit_sop.py` 补「多选用例 → 多任务 + 顺序 + 各一条附件」；前端弹窗用例改摘要断言 |
| 不变 | 调度（同设备串行、异设备并行）、重跑语义、上传里程碑来源（仍是一个任务） |
