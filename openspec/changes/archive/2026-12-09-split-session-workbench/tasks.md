## 1. 样式外置

- [x] 1.1 把 `SessionWorkbench.vue` 的 `<style scoped>` 按前缀拆成 `session-rail.css`、`session-pane.css`、`session-reports.css`，`.session-workbench` 与 `@media` 留在 `session-workbench.css`，四个文件放在 `components/` 同目录；验证：四个文件类名并集与原样式一致，无选择器遗漏。
- [x] 1.2 `SessionWorkbench.vue` 改为 `import` 这些 css，删除两个 `<style>` 块（`chat-markdown.css` 的引用改为 import）；验证：`npx prettier --check` 通过，页面样式与拆分前一致。

## 2. 区域组件

- [x] 2.1 新建 `SessionRail.vue`，承接会话栏模板，状态与回调全部由 props 与 emits 传入；验证：`npm run typecheck` 通过。
- [x] 2.2 新建 `SessionPane.vue`，承接消息面板模板；验证：`npm run typecheck` 通过。
- [x] 2.3 新建 `SessionReports.vue`，承接报告侧栏模板；验证：`npm run typecheck` 通过。

## 3. 状态下沉

- [x] 3.1 新建 `composables/useSessionList.ts`，承接会话列表、草稿、重命名、新建、删除与助手切换；验证：`npm run typecheck` 通过。
- [x] 3.2 新建 `composables/useSessionStream.ts`，承接消息分页、流式输出、发送、停止与附件；验证：`npm run typecheck` 通过。
- [x] 3.3 新建 `composables/useSessionReports.ts`，承接报告加载、分组与打开；验证：`npm run typecheck` 通过。
- [x] 3.4 `SessionWorkbench.vue` 改为编排壳：调用三个 composable，向三个区域组件传 props 与事件，自身不再包含业务函数；验证：`npm run typecheck` 通过，且该文件不超过 500 行。

## 4. 回归与收口

- [x] 4.1 跑 `npx vitest run tests/ai-assistant/p0/session-workbench.spec.ts tests/ai-assistant/p0/workbench-shell.spec.ts`，选择器失效处只修正定位、不改断言；验证：全部通过。
- [x] 4.2 从 `utils/frontend-whitelist.json` 删除 `SessionWorkbench.vue` 条目；验证：`python -m utils.check_gates --only vue-file-size` 通过。
- [x] 4.3 全量门禁 `python -m run check`；验证：33 项阻塞全绿。
