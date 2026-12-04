## 1. API 与类型

- [x] 1.1 `api/assistants.ts` 增加 `listSessions` / `createSession` / `closeThread`，`sendThread` 增加可选 `assistantId`；验证 typecheck 通过。
- [x] 1.2 `types.ts` 的会话/消息/日志补 `assistant_id`、`closed_at` 可选字段；验证 typecheck。

## 2. 会话台组件

- [x] 2.1 新建 `SessionWorkbench.vue`：左栏会话列表、新建/切换/关闭，右侧聊天区；空态与错误态。
- [x] 2.2 顶部助手切换器与「上下文共享」提示；运行中禁用切换。
- [x] 2.3 消息流按 `assistant_id` 显示头像/名称/报告入口；运行中显示停止。
- [x] 2.4 报告抽屉按助手分组，打开报告走 ticket。
- [x] 2.5 输入区复用 `ChatComposer`，发送带 `assistant_id`；附件沿用现有接口。

## 3. 页面接入与样式

- [x] 3.1 `index.vue` 聊天模式渲染 `SessionWorkbench`，配置模式保持原钉板；验证两种模式切换。
- [x] 3.2 工作台满高、左栏/消息流响应式；窄屏上下堆叠；样式门禁通过。

## 4. 测试与门禁

- [x] 4.1 新增/更新 vitest：默认会话台、无会话自动创建、切换助手发送带 assistant_id、关闭会话。
- [x] 4.2 `npm run typecheck` / `lint` / `lint:styles` / `vitest run tests/ai-assistant` / `npm run build` 通过。
- [x] 4.3 `openspec validate add-assistant-session-workbench` 通过。
