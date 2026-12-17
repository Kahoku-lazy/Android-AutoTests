## Context

当前 [api.py](/D:/Github/Android-AutoTests/backend/apps/task_list/api.py) 的 `dispatch_device` 只按 `device_serial` 检查同一设备是否已有 running 任务，`dispatch_case_authoring` 直接拉起无设备任务；[task_runner.py](/D:/Github/Android-AutoTests/backend/apps/task_list/task_runner.py) 的 `spawn_task_thread` 每个任务新建一条线程。多设备并行时全局任务数没有上限，模型、ADB 与报告资源可能被突发任务打满。动机见 proposal.md。

## Goals / Non-Goals

**Goals:**

- 用真实 `Task.status == running` 记录作为全局容量依据，限制同时运行的任务数。
- 容量满时保持 pending，容量释放后自动补位到其它设备和无设备任务。
- 保留同设备 FIFO、取消语义、孤儿恢复和现有任务执行流程。

**Non-Goals:**

- 不引入 Celery/RQ 等外部队列或新依赖。
- 不改变单任务执行线程模型、不改任务表结构、不新增迁移。
- 不改变 API 路径、响应信封、报告格式和前端行为。
- 不解决多进程部署下的分布式调度一致性；仅保证当前单进程线程模型下的调度正确性，并在设计中记录限制。

## Decisions

- **容量依据**：直接查询 `Task.objects.filter(status=TaskStatus.RUNNING).count()`，不引入进程内信号量。DB 状态是任务真实生命周期的权威来源，孤儿恢复和重启后中断处理也能自然修正容量；信号量需要额外生命周期管理，容易在异常路径泄漏。
- **进程内互斥**：在 `api.py` 使用可重入锁串行化派发决策与 `Task.objects.select_for_update()` 事务，避免两个并发派发同时读取到剩余容量后越过上限。
- **统一补位入口**：新增 `dispatch_pending_tasks()`：先按最早 pending 任务顺序遍历非空 `device_serial`，调用 `dispatch_device` 复用同设备 FIFO 与容量检查；再用剩余容量逐个拉起无设备 pending 任务。任务终态、工作线程退出、取消兜底、删除队列任务后都调用该入口，而不再只唤醒原设备。
- **配置位置**：在 `backend/config/settings.py` 读取 `TASK_MAX_CONCURRENT`，默认 4，最小 1；派发时每次读取 settings 值，便于环境变量和测试覆盖。`.env.example` 增加注释说明。
- **不重新激活失败线程**：容量满时只保持 pending，不创建线程也不写 started_at/heartbeat_at，避免孤儿巡检把等待容量的任务误判为 running 超时。

## 模块防火墙自检

- 只修改 `task_list` 自身 api、task_runner 和全局 settings；不新增跨 App import，不写其它 App 的业务表。
- 派发仍经 `task_list.api`；`task_runner` 通过 `api.dispatch_pending_tasks()` 调用，不直接操作其它模块内部实现。
- 前端与报告模块不改；调度状态仍落在 `Task` 自有字段。

## Risks / Trade-offs

- [默认上限从无限制变为 4] → 通过 `TASK_MAX_CONCURRENT` 可调；默认值保守，适合当前设备规模，部署时可按设备数提高。
- [多进程下容量竞争] → 当前任务线程与 `_workers` 本就是进程内资源；本次在单进程内用 RLock 保证。若未来多实例部署，需要外部队列或 DB 级全局锁，已在设计边界中明确。
- [补位扫描 pending 表] → 复用 `task_sweep_idx`/`task_dispatch_idx` 索引；只在任务结束或释放时执行，不进入列表轮询路径。
- [无设备任务可能被设备任务长期占用容量] → 每次释放后同一轮补位会扫描无设备任务；容量上限至少 1，避免饥饿时仍会随下一条设备任务结束获得机会。
