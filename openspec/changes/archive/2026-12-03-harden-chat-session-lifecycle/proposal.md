## Why

上一轮修完了会话归属、取消、报告编号与并发发送，但关闭/删除/失联三条生命周期仍有缺口：`DELETE` 只取消不记录「已关闭」，刷新后窗口又回来；运行中删除会先删目录、运行线程随后又把报告目录写出来；轮次所在进程异常退出时，`running` 状态要等服务重启才被清扫，用户会一直看到「运行中」。这次补齐关闭状态、删除清理与读取时的失联判定。

## What Changes

- 新增对话栏关闭状态：`closed_at` 字段；关闭时若有运行中轮次先取消，记录关闭时间；默认列表不再返回已关闭对话栏，`include_closed=1` 可查；按 id 读取已关闭对话栏仍可查看历史。
- 新增关闭接口 `POST /api/ai/assistants/threads/{thread_id}/close/`；删除接口语义不变（真删）。
- 删除对话栏时同时清理该栏报告目录；运行中删除后，本轮收尾不得重新创建报告目录。
- 读取对话栏详情时，若状态为 `running` 且心跳已超时，就地标记 `interrupted`，不等待进程重启；新鲜心跳与其他实例的轮次不受影响。
- 补对应接口/集成测试。

不在本次范围：前端「已关闭」入口、周期后台清扫、多实例取消路由、消息分页。

## 关联文档

无 PRD 编号：由会话台代码复查的生命周期问题直接触发，属于后端一致性修复。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `ai-assistant-test-chat`: 增加关闭状态与默认列表过滤、删除清理、失联轮次读取时判定三条行为。

## Impact

- 后端：`backend/apps/ai_assistant/models.py` + 迁移、`services/assistant_threads.py`、`views_drf.py`、`urls.py`、`api.py`。
- 测试：`tests/ai_assistant/api/test_assistant_threads.py`、`test_assistant_thread_logs.py`，新增关闭/删除/失联用例。
- 前端不改；现有删除与取消行为保持。
- 数据：新增可空 `closed_at`，存量线程默认未关闭，不需要数据回填。
