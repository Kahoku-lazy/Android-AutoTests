## Context

`SessionWorkbench.vue` 现为单文件 1624 行，结构已经按区域分开：脚本 1–557 行、模板 559–874 行、样式 876–1624 行。模板里是三个并列区块——会话栏 `aside.session-rail`（564–661）、消息面板 `section.session-pane`（663–834）、报告侧栏 `aside.session-reports`（836–872）。动机见 proposal.md 的 Why。

约束：`vue-file-size` 以 500 行为上限且只豁免白名单内的文件；prettier 会还原手工压行，所以不能靠删空行过门禁；`ai-assistant-session-workbench` 规格的六条需求不变。

## Goals / Non-Goals

**Goals:**

- 每个 `.vue` 文件不超过 500 行，样式全部外置。
- 区域组件只接收 props 与 emits，不各自发请求；请求与状态留在 composable。
- 拆分后 `SessionWorkbench.vue` 只做编排：持有 composable，把数据与回调传给三个区域组件。

**Non-Goals:**

- 不改交互、文案、样式结果与接口。
- 不引入 `defineModel`、provide/inject 或新的状态库。
- 不调整 `chat-markdown.css` 的内容，只改它的挂载位置。

## Decisions

### D1 按区域切三个组件

| 组件 | 来源 | 职责 |
|---|---|---|
| `SessionRail.vue` | 模板 564–661 行 | 会话列表、新建、重命名、删除、收起、打开报告 |
| `SessionPane.vue` | 模板 663–834 行 | 消息流、流式输出、输入区、附件、停止、加载更早 |
| `SessionReports.vue` | 模板 836–872 行 | 按助手分组的报告列表与打开 |

备选：按「列表项 / 消息气泡 / 输入框」再切一层。否决——三块各自都在 500 行以内，再切会制造只透传 props 的空壳组件。

### D2 样式外置并按区域拆

内联 `<style scoped>` 按选择器前缀拆成 `session-rail.css`、`session-pane.css`、`session-reports.css`，布局与响应式（`.session-workbench`、`@media`）留在 `session-workbench.css`。组件用 `import "./xxx.css"` 挂载，不再写 `<style>` 块。

scoped 会给选择器加数据属性。外置后选择器变成全局，但全部类名都以 `session-`、`rail-`、`report-` 开头，只在本组件树内使用，无重名风险。备选：保留 `<style scoped src>`。否决——它仍占组件行数，且 750 行样式是超标的主体。

### D3 状态收进一个 composable

脚本里的状态是一张网：`openSession` 同时改列表、草稿、消息与报告，`refresh` 既写消息又触发流式输出，`deleteSession` 删除后还要重建会话。按三块切会让三个 composable 互相调用对方的内部状态，形成循环依赖。

因此状态全部收进 `composables/useSessionState.ts`，壳组件只做解构与传参。复杂度从「一个 1624 行的组件」变成「一个 97 行的壳 + 一个纯逻辑文件」，而 `.vue` 文件才是 500 行门禁的对象。

备选：三个 composable 通过回调参数解耦。否决——每个函数都要多接三到五个回调，调用关系比现在更难读，收益只是文件数。

实施时发现 `hasMore` 不能在模板里直接用：Vue 把它当成 DOM 属性 `hasmore` 的绑定而不是脚本变量。壳组件解构时改名为 `moreMessages`。

### D4 白名单在拆分验证通过后删除

`utils/frontend-whitelist.json` 的 `SessionWorkbench.vue` 条目在 `vue-file-size` 对拆分后的文件全部通过后再删。先删会让门禁在拆分中途变红，不利于定位问题。

## 模块防火墙自检

- 只动 `frontend/src/modules/ai-assistant/` 与 `frontend/tests/ai-assistant/`，不新增跨模块 import。
- 不触及后端，无跨 App import，无 INSERT/UPDATE/DELETE。
- 前端不新增数据访问；报告打开仍走现有 `openReport` 调用的接口。
- 不涉及仪表盘。

## Risks / Trade-offs

- [外置样式失去 scoped，类名泄漏到全局] → 类名前缀已隔离；拆分后用 `rg` 确认这些类名只出现在本目录。
- [composable 拆分时漏传某个 ref，运行时才暴露] → 现有 `session-workbench.spec.ts` 与 `workbench-shell.spec.ts` 覆盖会话切换、发送、报告入口，拆分后原样跑通作为回归。
- [区域组件 props 过多] → 可接受。props 明确好过把请求散进多个组件。
