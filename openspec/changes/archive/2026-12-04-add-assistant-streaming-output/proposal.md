## Why

模型在服务端已经逐 token 产出，但前端只能轮询到整段消息，长回复看起来像一次性跳出。需要把过程增量通过 `stream.jsonl` + `after` 游标暴露给前端，先做短轮询版本。

## What Changes

- 每轮在报告目录写 `stream.jsonl`：`start` / `delta` / `thinking` / `tool` / `done`，按 `seq` 追加。
- 新接口 `GET /api/ai/assistants/threads/{id}/stream/?after=N`，归属校验后返回新增行与线程状态。
- 会话台运行中每 400ms 增量拉取，显示「正在输出」草稿消息；完成后用最终消息替换。
- 流文件缺失或旧轮 `done` 未清时返回空行，前端回退到整段轮询。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 流式过程输出。
