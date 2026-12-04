## Why

`frontend/src/modules/ai-assistant/components/SessionWorkbench.vue` 有 1624 行，其中样式约 750 行、模板约 315 行、脚本约 557 行，是 `vue-file-size` 门禁唯一需要白名单豁免的新文件（`utils/frontend-whitelist.json` 于 2026-12-04 登记，计划写明拆到 500 行以内）。文件越大，会话栏、消息流、报告侧栏三块改动越容易互相踩踏，也挡住了排在它之后的 `rework-ai-task-zone-workbench`。

## What Changes

- 把 `SessionWorkbench.vue` 拆成一个编排壳加三个区域组件：会话栏、消息面板、报告侧栏。
- 样式从组件内联块外置到独立 `.css` 文件，按区域拆分，组件内不再写 `<style>` 块。
- 会话列表、消息流与流式输出、报告侧栏的状态与请求各自收进一个 composable，壳只负责接线。
- 拆分后每个 `.vue` 文件不超过 500 行，并从 `utils/frontend-whitelist.json` 移除 `SessionWorkbench.vue` 这一条。
- **BREAKING**：无。不改任何可见行为、接口、文案与样式结果。

## 关联文档

无关联 PRD。来源是 `utils/frontend-whitelist.json` 中 `SessionWorkbench.vue` 条目的拆分计划（2026-12-04），属于纯结构重构。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。`ai-assistant-session-workbench` 的六条需求（会话台形态、助手切换、身份与报告、附件与停止、自定义名称、草稿隔离）全部保持不变，本变更只移动代码位置。

## Impact

- 前端：`frontend/src/modules/ai-assistant/components/SessionWorkbench.vue` 及同目录新增的区域组件、样式文件与 composable。
- 测试：`frontend/tests/ai-assistant/p0/session-workbench.spec.ts`、`workbench-shell.spec.ts` 的断言保持，选择器若因拆分失效则同步修正，不新增行为用例。
- 门禁：`utils/frontend-whitelist.json` 删除对应条目后，`vue-file-size` 仍须通过。
- 不涉及后端、API、数据库与路由。
