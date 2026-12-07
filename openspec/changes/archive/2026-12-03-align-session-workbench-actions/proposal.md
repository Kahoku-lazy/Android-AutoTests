## Why

实机反馈：删除入口应落在每个会话卡片右上角，不是聊天区右上角；模型切换应紧跟发送按钮右侧。现有 spec 仍写「聊天区右上角」与「输入区右侧」，需要同步。

## What Changes

- 删除入口改为每个会话卡片右上角图标；聊天区头部不再放删除。
- 模型切换器放在发送按钮右侧，与上传/输入/发送同一行。
- 移除会话栏底部「离开页面不中断」提示。

## Capabilities

### Modified Capabilities

- `ai-assistant-session-workbench`: 删除入口位置与模型切换位置。

## Impact

仅前端 `SessionWorkbench.vue` / `ChatComposer.vue`；无接口变化。
