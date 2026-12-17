## Why

当前调度只保证同一设备串行，每个任务直接启动一条 daemon 线程；当多设备、多用户同时提交时，模型调用、ADB 操作和报告写入会随 running 任务数无上限增长，缺少背压。需要在不改变设备 FIFO 队列和任务执行语义的前提下增加全局并发上限。

## What Changes

- 增加 `TASK_MAX_CONCURRENT` 配置（默认 4，通过环境变量配置），限制同时处于 `running` 状态的任务总数。
- 任务派发前先检查全局容量；容量已满时任务 MUST 保持 `pending`，不得提前写入 `running`。
- 增加统一的任务补位调度：任一任务终态写入、工作线程释放设备、取消兜底或删除排队任务后，按设备最早 pending 顺序拉起排队任务，并处理无设备的任务。
- 保留同设备 FIFO 串行、不同设备在容量允许时并行、取消终态不被覆盖和孤儿任务中断恢复等既有规则。
- 增加任务并发上限、跨设备补位、同设备 FIFO 和无设备任务补位的测试，并在 `.env.example` 增加配置说明。

## 关联文档

无关联 PRD 编号；本次依据现有 `ai-task-device-dispatch` 规格与当前线程派发实现，补齐全局并发背压。

## Capabilities

### New Capabilities

### Modified Capabilities

- `ai-task-device-dispatch`: 增加全局并发上限与容量释放后的跨设备/无设备 pending 任务补位调度。

## Impact

- `backend/config/settings.py`：新增 `TASK_MAX_CONCURRENT`。
- `backend/apps/task_list/api.py`：派发函数增加容量检查，新增统一补位调度，并调整终态/删除后的释放触发。
- `backend/apps/task_list/task_runner.py`：任务释放与取消兜底改走统一补位调度。
- `.env.example`：补充配置说明。
- 测试：`tests/task/api/` 新增并发调度灰盒用例；需要回归 `tests/task` 与 `tests/report`。
- 兼容性：任务状态、接口路径、报告定位和执行流程不变；默认并发上限为 4，可通过环境变量调整。
