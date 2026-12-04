## Context

UI-1 已有双模式壳与配置钉板；会话后端已提供跨助手 sessions、每轮 assistant_id、历史回放、关闭接口。现有 `chat.vue` 是单助手页，可复用其输入/附件/报告逻辑，但不能直接套多会话。

## Goals / Non-Goals

**Goals:**

- 新 `SessionWorkbench` 组件：会话列表、聊天区、助手切换、报告抽屉、输入区。
- 接 sessions / send(assistant_id) / close。
- 消息与报告按助手显示。

**Non-Goals:**

- 流式输出、已关闭历史入口、跨设备实时同步。

## Decisions

### 1. 新组件而不是改造 chat.vue

`chat.vue` 依赖路由 `assistantId`、单会话轮询；会话台需要多会话列表与切换。新建 `SessionWorkbench.vue`，复用 `ChatComposer` 与 API 函数；旧对话页保留兼容。备选：在 chat.vue 上加模式分支，状态会交叉，放弃。

### 2. 会话列表与当前会话

挂载时 `listSessions()`；无会话则 `createSession()` 并选中。轮询只轮询当前会话；列表每 4 秒刷新一次，用于其它窗口状态。切换窗口前清空待发附件并刷新详情。

### 3. 助手切换

当前助手取 `session.assistant_id` 或列表第一位；切换只改本地选中，下一条 `sendThread` 带 `assistant_id`；运行中禁用。后端负责历史回放，前端按消息的 `assistant_id` 显示身份。

### 4. 报告抽屉

复用 `listThreadLogs`，按 `assistant_id` 分组；打开报告仍走 ticket。日志缺失 assistant_id 时归到会话当前助手。

### 5. 视觉与布局

工作台在页面内容区满高：左栏 `minmax(220px, 280px)`，右侧消息流占满；窄屏改为上下堆叠。白纸底沿用 `.ai-shell`；卡片/气泡用现有 token。

## 模块防火墙自检

- 只改 `frontend/src/modules/ai-assistant/`；不新增跨模块依赖。
- 复用 `ChatComposer`、现有 API 与类型；不改后端。
- 不新增依赖。

## Risks / Trade-offs

- [多会话轮询成本] → 只轮询当前会话，列表低频刷新。
- [切换窗口丢附件] → 切换前清空并提示，与旧对话页一致。
- [助手切换后消息头识别] → 依赖后端 `assistant_id`；缺失时回落会话当前助手。
