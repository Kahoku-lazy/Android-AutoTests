## Why

平台助手需要从「助手看板」变成「聊天优先的工作台」：默认进入聊天，配置收进第二个模式。后端会话模型尚未就绪，先把不依赖它的壳、双模式、聊天入口与白纸视觉落地，让页面结构先对齐原型。

## What Changes

- `/ai-assistant` 默认进入聊天模式；`?mode=config` 进入配置模式；模式切换在同一页完成，不新增路由层级。
- 聊天模式展示助手卡（只保留「对话」动作），点选后进入既有 `/ai-assistant/:id/chat`。
- 配置模式沿用现有助手卡、工作流区、评测与新建入口。
- 页头只保留「平台助手」标题；模式切换放在正文工具条。
- 页面使用白纸底（局部覆盖 token，不改全局）。
- 本批不实现跨助手共享上下文、会话窗口栏与流式输出；这些等会话模型。

## 关联文档

无 PRD 编号：由会话台原型与「UI-1」批次直接触发，属于页面结构改造。

## Capabilities

### New Capabilities

- `ai-assistant-workbench`: `/ai-assistant` 双模式壳、聊天入口、配置入口与页头/工具条布局。

### Modified Capabilities

无。

## Impact

- 前端：`frontend/src/modules/ai-assistant/index.vue`、`routes.ts`（如需 query 约定）、模块样式。
- 复用：`WorkbenchHeader`、`SectionBar`、`AssistantCard`、`SopWorkflowSection`、`DoodleBtn`、三态组件。
- 不改后端接口；不引入新依赖。
