## Context

见 proposal.md - Why。当前事实：`chat.vue` 用 `<p class="ai-chat__bubble">{{ item.content }}</p>` 直接插值，配合 `white-space: pre-wrap` 保留换行；全仓前端没有任何 Markdown 渲染实现（`grep marked|markdown-it|DOMPurify|v-html` 零命中），`vue/no-v-html` 在 eslint 里是关闭的。助手回复本身就是 Markdown（用例文档、`## 范围与假设`、表格）。

## Goals / Non-Goals

- Goals：助手气泡按 Markdown 渲染且不被 XSS 利用；排版落主题令牌；用户气泡保持纯文本。
- Non-Goals：不做语法高亮（代码块只给等宽 + 浅底）、不做流式增量渲染、不做 Mermaid、不在后端预渲染、不改消息存储。

## Decisions

### D1 用 `markdown-it` + `html: false`，不引入 DOMPurify

`markdown-it` 在 `html: false` 下会把原始 HTML 当文本转义，输出里不可能出现消息自带的标签，因此不需要再挂一层净化器。`markdown-it` 的 `validateLink` 默认就拒绝 `javascript:` / `vbscript:` / `data:`（图片白名单除外）。**备选**：`marked` + `DOMPurify` —— 多一个依赖、还多一条「忘了净化」的风险路径；**备选**：自写渲染器 —— 表格/嵌套列表/normalize 细节太多，不值。

版本：`markdown-it@15`（运行时）+ `@types/markdown-it`（仅类型）。

### D2 渲染只落在助手气泡

用户消息是需求原文，常带 `#`、`1.`、`---`；把它们解释成标题/分隔线会改变用户看到的原文，也会让「我刚才贴的文本长什么样」失真。所以模板上按 `item.role` 分支：助手走 `v-html`，用户仍走插值 + `pre-wrap`。

### D3 链接统一外开

覆盖 `renderer.rules.link_open`：给每个链接补 `target="_blank"` 与 `rel="noopener noreferrer"`。对话页在平台内是独立页面，外链新开不打断当前轮次。

### D4 排版走主题令牌，不新造一套

`.ai-chat__bubble--md` 只做「容器内 Markdown 元素」的排版：`h1–h2` 用 `--app-size-xl`(24)、`h3–h6` 用 `--app-size-sm`(20)、正文继承 20；`code/pre` 用 `--font-mono` + `--app-bg-subtle` + 实线 1px 边框；表格 `border-collapse` + `--app-border-strong` 1px 实线、外层 `overflow-x:auto`；引用用 4px 左实线 + `--app-text-secondary`。所有间距取 4/8/16/24 刻度，字号不写字面量（style 门禁会拦）。

### D5 体积

`markdown-it` gzip 约 35KB，只被对话页懒加载分块引用，不进首屏 entry；`bundle-budgets.json` 的 `total_js_kb` 预算是 632KB、基线 573.9KB，加进来仍有余量（以 `python -m run check` 的 `bundle-budget` 门禁实测为准）。

## Risks / Trade-offs

- [将来若有人把 `html` 打开，XSS 立刻成立] → 渲染器单例在 `helpers/markdown.ts` 里创建，配置只有这一处；新增用例断言原始 HTML 被转义。
- [表格/代码块撑破气泡] → 表格外层 `overflow-x:auto`，`pre` 同；气泡本身 `max-width: 72ch`，不裁剪页面。
- [长回复渲染开销] → 每条消息渲染一次并缓存到 computed？本轮不做缓存：消息条数有限，markdown-it 渲染 10KB 文本在毫秒级；若后续出现卡顿再加 `memo`。
- [排版与气泡的 `white-space: pre-wrap` 冲突] → `--md` 修饰类显式 `white-space: normal`，由块级元素负责换行。

## Migration Plan

纯前端：随对话页分块发布，无迁移、无回滚数据面；回滚 = revert 提交（`markdown-it` 依赖一起回退）。

## Open Questions

无。
