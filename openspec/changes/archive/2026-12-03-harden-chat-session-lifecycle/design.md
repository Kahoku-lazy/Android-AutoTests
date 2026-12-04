## Context

见 `proposal.md`。现有 `AIAssistantThread` 只有 `status`，没有「已关闭」维度；删除只清附件目录，不清报告目录；`sweep_stale_running` 只在启动时调用。本次改动只碰后端与测试，不改前端。

## Goals / Non-Goals

**Goals:**

- `closed_at` 表达关闭，默认列表隐藏，按 id 仍可读。
- 删除同时清理报告目录，运行中删除不留孤儿。
- 读取详情时就地判定心跳超时的 `running` 轮次。

**Non-Goals:**

- 已关闭列表的前端入口、后台周期清扫、多实例取消、消息分页。

## Decisions

### 1. `closed_at` 与 `status` 解耦

- 新增 `closed_at` 可空时间字段，不新增状态枚举，避免与 `cancelled/interrupted/done` 冲突。
- `close_thread`：运行中先 `cancel_thread`，再写 `closed_at`；已结束则只写 `closed_at`。
- 列表默认 `closed_at__isnull=True`；`include_closed=1/true` 时不过滤。
- 按 id 读取不检查 `closed_at`，关闭不等于删除。
- 备选：新增 `closed` 状态。会和「关闭时先取消」叠加两个状态，查询要处理组合，放弃。

### 2. 关闭接口独立

- 新增 `POST /api/ai/assistants/threads/{thread_id}/close/`；现有 `DELETE` 继续表示取消，`/delete/` 继续表示真删。
- 不改变前端现有按钮语义，新页面再消费 close。

### 3. 删除清理报告目录

- `delete_thread` 删除 DB 行、附件目录、报告目录（`ASSISTANT_LOG_ROOT/<assistant_id>/<thread_id>`），最后 `drop_thread`。
- 运行中删除：`delete_thread` 先取消（view 已调用 `cancel_thread`），`_run_turn` 的 `finally` 检查线程是否还存在；不存在则再次清理该栏报告目录，覆盖「删除后 `_reply` 又写文件」的竞态。
- 备选：延迟删除到轮次结束。会让删除接口挂起，放弃。

### 4. 读取时判定失联

- 新增 `interrupt_if_stale(thread, now=None)`：仅当 `status=running` 且 `heartbeat_at` 早于 `STALE_SECONDS`（或为空且 `updated_at` 早于阈值）时更新为 `interrupted`，返回是否更新。
- 详情 GET 在归属校验后调用并 `refresh_from_db`；列表仍按原样返回，避免每 2s 全表 UPDATE。
- 幂等：已不是 running 时直接返回 False。
- 备选：后台周期线程。需要生命周期管理与测试隔离，留到后续。

## 模块防火墙自检

- 只改 `backend/apps/ai_assistant/` 与测试；跨模块调用仍经 `api.py`。
- 报告目录清理在本 App service 内，直接操作日志根目录，不新增跨 App 依赖。
- 不新增依赖、不改前端、不触碰引擎接口。

## Risks / Trade-offs

- [关闭后列表默认隐藏，现有前端没有入口查看已关闭] → API 支持 `include_closed`，前端后续接。
- [运行中删除与轮次收尾竞态] → `finally` 再清理一次；仍极端情况下可能留空目录，后续清理任务兜底。
- [读取时判定会把其他实例上心跳超时的轮次标中断] → 与既有 `sweep_stale_running` 同一阈值，正常心跳不受影响。
- [迁移新增可空字段] → 存量默认未关闭，无需回填。
