## Why

三处缺口：

1. **创单不校验设备**：任务 312/313 绑了已拔掉的 `RF8N21MSW7A`，开跑 1 秒内被判「平台错误」，用户只看到一个红叉，不知道是设备没插。
2. **取消没有报告**：`bound_sop` 对 `RunCancelled` 直接 `raise`，跳过 `capture.abort()`，取消的任务只有一句「用户关闭」，已执行的步骤没有任何记录。
3. **项目卡片**：标题在图标下方另起一行，删除键是最小化的 `×`，不是通用删除图标、也没有红色填充。

## What Changes

- **创单/重跑前实时校验设备**：提交时比对 adb 当前可连接的序列号，不在其中则拒绝并提示「选中的设备已断开，任务无法开始」（后端 400 + 前端提交前先刷新列表）。
- **取消也产报告**：`run_bound_sop` 捕获 `RunCancelled` 时走 `capture.abort()`，写出带「运行中断」标注的部分报告；`task_runner` 在取消分支把报告定位写进任务结果，任务清单可直接打开。
- **项目卡片**：标题与图标同一行（标题在图标右侧），删除键改成通用删除图标（垃圾桶）＋红色填充。

## 关联文档

依据：`openspec/specs/task-execution-lifecycle`（终态与报告边界）、`openspec/specs/sop-task-run`（设备序列号）、`openspec/specs/frontend-doodle-sketch-card`（卡片）；代码：`engines/backend_bridge/workflow/bound_sop.py`、`backend/apps/task_list/task_runner.py`、`backend/apps/task_list/views.py`、`frontend/src/shared/components/SketchCard.vue`。

## Impact

| 面 | 影响 |
| --- | --- |
| 后端 | `task_list/views.py`（创单与重跑的设备校验）、`task_list/task_runner.py`（取消分支写报告定位） |
| 引擎 | `backend_bridge/workflow/bound_sop.py`（取消时产报告） |
| 前端 | `TaskCreateDialog.vue`（提交前校验）、`SketchCard.vue`（标题与删除键）、`lucide-registry.ts`（登记 trash-2） |
| 行为变化 | 取消的任务从「无报告」变成「有报告」；断开设备创单从「跑起来再失败」变成「提交即拒绝」 |
