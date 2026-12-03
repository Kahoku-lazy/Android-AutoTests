# ai-assistant

改这个模块时会碰到别的模块，代码里看不出的边界：

- 创建任务只在 `/tasks`。本模块的助手卡、工作流卡不放任务按钮、任务链接或任务弹窗。
- 工作流选项不由本模块直接提供给任务清单。任务清单走自己的 `/api/tasks/workflow-options/`。
- 助手名片与测试对话只走 `api/assistants.ts`。不恢复已删除的 `api/agents.ts`。
- `/ai-assistant/agents` 与 `/ai-assistant/agent/:id` 已下线。恢复任一路径要先走 OpenSpec。
- 对话页的助手名由工作台 `openChat` 经路由 `query.name` 带入。不在对话页为了显示名字再请求一次助手列表。
