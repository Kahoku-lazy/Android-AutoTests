## Why

任务页每 10 秒轮询列表时，序列化访问 `.only()` 之外的延迟字段并逐行查询工作流名称，产生随任务数放大的 N+1 查询；报告文档和截图的每次读取还会重建全量报告盘点，在多任务、多截图场景下放大数据库与文件解析开销。现在需要在不改变响应契约和报告可见性语义的前提下消除这些重复开销。

## What Changes

- 任务列表查询补齐序列化所需字段，批量读取工作流名称，并改用任务记录的 `workflow_id` 列做精确筛选，同时回填历史任务的工作流编号。
- 为任务列表、设备派发、孤儿巡检和报告盘点相关的查询增加数据库索引。
- 任务页轮询在浏览器标签页隐藏时暂停，恢复可见时立即补拉一次；仍遵守 10 秒间隔与慢请求跳过规则，不新增独立统计定时器。
- 报告文档和媒体接口按 `run + name` 直接定位报告归属任务，不再为每次请求构建全量报告盘点；报告文档解析结果按文件指纹缓存，文件变化时自动失效。
- 补充查询预算、工作流精确筛选、报告归属直查与文档缓存回归测试，并生成对应迁移。
- 保持既有接口路径、响应信封、任务执行流程、设备调度与报告可见范围不变。

## 关联文档

无关联 PRD 编号；本次依据现有 `task-list-module`、`report-document-viewer` 规格与当前代码性能分析落地，目标是补齐既有查询预算并降低报告访问开销。

## Capabilities

### New Capabilities

### Modified Capabilities

- `task-list-module`: 工作流筛选改为按任务字段精确匹配；任务页轮询在页面隐藏时暂停、恢复可见时补拉。
- `report-document-viewer`: 报告文档与媒体归属校验直接定位当前报告任务，不依赖全量报告盘点；同文件报告文档解析可复用缓存。

## Impact

- `backend/apps/task_list/`：`views.py`、`api.py`、`models.py`、`task_runner.py` 与新增迁移。
- `backend/apps/report_generator/`：`report_documents.py`、`views.py`（保持只读边界，不改写业务表）。
- `frontend/src/modules/task-list/composables/useTaskList.ts` 与任务列表单测。
- 测试：`tests/task/api/`、`tests/report/integration/`、`frontend/tests/task-list/p0/`。
- 兼容性：任务列表响应字段不变，但历史任务的工作流编号会在迁移时回填；报告 404/越权语义保持不变。
