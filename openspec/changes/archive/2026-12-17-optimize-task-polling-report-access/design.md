## Context

`task-list-module` 已要求 `GET /api/tasks/` 单次 SQL 不超过 5 条且不随任务数放大，但当前列表视图使用 `.only()` 后序列化仍访问被排除的字段，并且 `_workflow_name` 逐行查询工作流；报告文档与截图接口则通过 `build_report_inventory` 扫描最多 1000 条任务和 1000 条助手消息来判定可见性，且每次重新解析整份 `.report.json`。本次只优化这些读路径，不改变任务执行、设备调度和报告可见性规则。

## Goals / Non-Goals

**Goals:**

- 任务列表查询恢复为与任务数量无关的查询预算，同时保持 `tasks[]` 字段和取值语义不变。
- 工作流筛选按 `Task.workflow_id` 精确匹配，并回填历史任务字段。
- 报告文档与媒体访问按 `run + name` 直接定位归属任务，不触发全量盘点；同一报告文件未变化时复用解析结果。
- 页面隐藏时暂停任务列表轮询，恢复可见时补拉。

**Non-Goals:**

- 不改变任务提交、派发、执行、取消和报告生成流程。
- 不引入新依赖、外部队列、对象存储或 WebSocket。
- 不调整报告文档格式、报告列表扫描上限和返回行数上限。
- 不合并任务列表与统计接口，不改变现有 API 路径和响应信封。

## Decisions

### 任务列表：补齐字段、单次工作流映射与精确筛选

- 在 `TASK_LIST_FIELDS` 中补齐序列化会访问的 `workflow_id`、`release_version`、`orchestration`、`kind`、`case_identity`，避免延迟字段查询。
- 视图每次请求只读取一次全部工作流选项，构造 `workflow_id -> name` 映射并传入 `serialize_agent_task_row`；序列化器优先使用映射，缺失时保持原有回退逻辑。这样列表请求不再按行查询工作流。
- 视图使用 `Task.workflow_id` 精确筛选，非法整数返回空列表；不改变无筛选时的行为。为兼容历史数据，新增迁移按结果 JSON 回填为空的任务 `workflow_id`，并让重跑任务在创建时写入解析出的工作流编号。
- 在 `Task.Meta` 增加 `(created_by, task_kind, id)`、`(device_serial, status, id)`、`(status, heartbeat_at)`、`(created_by, workflow_id, id)`、`(created_by, status, finished_at)` 五个复合索引。备选方案是只加 `workflow_id` 单列索引，但列表、派发、巡检和报告盘点都有不同的过滤前缀，复合索引更贴合当前查询。

### 报告访问：直接定位与文档解析缓存

- `report_row` 不再调用 `build_report_inventory`。对于终止任务（`completed`/`failed`/`success`）在 `Task` 上按 `created_by`、状态和结果中的 `run` 候选筛选，解析结果 JSON 后精确比对 `report_run` 与去后缀的 `report_name`；取消任务沿用现有取消行回填语义。越权、名称不匹配和缺失都返回 `None`，接口继续返回 404。
- 这样把文档/媒体接口的查询从“全量任务与助手消息盘点”降为只定位当前 `run` 的少量候选；归属规则仍在报告模块内完成且保持只读，不写任何业务表。
- `_load` 改为按报告文件绝对路径、修改时间和大小组成的指纹缓存解析结果（进程内 LRU，上限 32），文件变化自动失效；不缓存鉴权结论，避免权限状态过期。

### 前端轮询：可见性暂停与补拉

- 在 `useTaskList` 注册 `visibilitychange` 监听：页面隐藏时停止定时器，恢复可见且仍有非终态任务时立即静默 `load(true)`；定时器仍保持 10 秒间隔和 `inFlight` 跳过机制。监听器在卸载时移除。
- 不在隐藏期间清空任务列表，不改变现有 keep-alive 的 `onActivated`/`onDeactivated` 行为。

## 模块防火墙自检

- `task_list` 继续只通过 `ai_assistant.api` 的既有接口读取工作流，不 import `ai_assistant` 的 views/services；新增的迁移只写 `task_list.Task`。
- `report_generator` 只读 `task_list.Task` 与 `case_identity`，不 import `task_list` 的 views/runner/service，不写任何业务表；报告文档缓存只保存内存解析结果。
- 前端不新增数据库访问或跨模块依赖。

## Risks / Trade-offs

- [历史任务工作流字段回填遗漏] → 迁移按结果 JSON 解析并跳过无法解析的行，筛选侧只对合法整数生效；保留旧结果字段不被删除，必要时可再次回填。
- [直接定位依赖结果 JSON 的 `report_run` 子串] → 使用 `created_by`、状态索引缩小候选，再在 Python 中精确比对 `run` 与 `report_name`，错误候选不会获得可见性。
- [进程内文档缓存占用内存] → 以 32 份为上限，按路径、修改时间、大小失效；报告文件不可变场景命中率高。
- [页面隐藏期间任务在后台完成] → 恢复可见时条件判断仍基于隐藏前的非终态任务，因此会立即补拉并刷新到终态。
- [迁移增加索引与回填耗时] → 回填只处理 `workflow_id` 为空的任务；索引为普通加法迁移，反向迁移可移除索引且不丢结果字段。
