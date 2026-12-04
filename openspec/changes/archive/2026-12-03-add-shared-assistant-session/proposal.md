## Why

会话台原型要求「一个会话里可以换助手，上下文继续」。现有实现是线程绑定一个助手、首轮冻结快照、Agent 按线程缓存，换助手就只能换线程，上下文断在助手边界。本变更把「会话」和「助手」拆开：会话承载历史，每一轮记录当时使用的助手与快照，切助手时重建 Agent 并回放历史。

## What Changes

- **BREAKING** 对话栏不再绑定唯一助手：`assistant_id` 改为「最近使用/默认助手」；每一轮由发送请求指定助手，用户消息记录本轮 `assistant_id` 与快照。
- **BREAKING** 每轮使用该助手当前已发布版本，不再沿用首次发送时的旧快照；历史轮次保留当时快照与报告。
- 切换助手时，新建/复用该助手的 Agent，并把本栏历史消息回放进去，保证上下文连续。
- 新增跨助手的会话列表与创建接口：`GET/POST /api/ai/assistant/sessions/`；发送接口接受 `assistant_id`。
- 消息与日志返回 `assistant_id`；报告目录按本轮助手落盘，日志列表可按助手分组。
- 兼容旧前端：不传 `assistant_id` 时使用对话栏当前助手。

不在本次范围：前端窗口栏与切助手 UI（UI-2）、流式输出、历史摘要压缩、跨设备实时同步。

## 关联文档

无 PRD 编号：由会话台原型的「会话内切助手」需求直接触发。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `ai-assistant-test-chat`: 会话与助手解耦、每轮最新快照、切助手回放历史、会话列表跨助手。

## Impact

- 后端：`models.py` + 迁移、`services/assistant_threads.py`、`views_drf.py`、`urls.py`、`api.py`。
- 引擎：`engines/backend_bridge/agents/thread_run.py`（缓存键、历史注入）。
- 测试：`tests/ai_assistant/api/test_assistant_threads.py`、`integration/test_turn_loop.py`。
- 前端：现有对话页不传 `assistant_id` 仍可工作；UI-2 再接入。
- 数据：消息表新增可空字段，存量线程按「当前助手 + 原快照」回填。
