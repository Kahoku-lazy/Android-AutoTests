## Why

会话多起来后左栏只能滚动找；需要按对话名或助手名搜索，搜索时不能因为空结果自动新建会话。

## What Changes

- 会话列表接口支持 `q`：匹配对话标题或助手显示名，仍按用户隔离。
- 会话台左栏增加搜索框，250ms 防抖；搜索期间空结果只显示空列表，不自动新建。
- 清空搜索后恢复完整列表并选中可用会话。

## Capabilities

### Modified Capabilities

- `ai-assistant-session-workbench`: 会话搜索。
