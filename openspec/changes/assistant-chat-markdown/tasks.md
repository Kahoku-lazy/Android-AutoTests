## 1. 规格与方案

- [x] 1.1 四件产物齐备且 `openspec validate assistant-chat-markdown --strict` 通过（实测：`is valid`）

## 2. 依赖与渲染器

- [x] 2.1 安装 `markdown-it@15` 与 `@types/markdown-it@14`，验证：`package.json`/`package-lock.json` 记录版本、`vite build` 与 `bundle-budget` 门禁通过
- [x] 2.2 新增 `frontend/src/modules/ai-assistant/helpers/markdown.ts`（`html:false`、`linkify:true`、`breaks:true`、链接补 `target=_blank` 与 `rel=noopener noreferrer`），验证：`chat-markdown.spec.ts` 5 项通过（标题/列表、表格/代码、原始 HTML 转义、`javascript:` 丢弃、空串）

## 3. 对话页接入

- [x] 3.1 `chat.vue` 助手气泡改 `v-html="renderMarkdown(item.content)"`，用户气泡保持插值 + `pre-wrap`，验证：`assistant-chat.spec.ts` 新增用例断言助手侧出现 `<h2>`/`<li>`、用户侧仍是 `<p>` 且带 `#`
- [x] 3.2 新增**非 scoped** 的 `chat-markdown.css` 承载 `.ai-chat__bubble--md` 排版（标题 24/20、正文 20、代码等宽浅底、表格外包滚动层、引用 4px 左实线、链接下划线），验证：`node tests/check-style-gates.mjs` 通过；真机测得 `h2` 计算字号 24px、宽表 `scrollWidth 1724 > clientWidth 590`
  - 踩坑记录：`v-html` 子节点没有 `data-v-*`，写在 scoped 的 `chat.style.css` 里的 `.ai-chat__bubble--md h2` 全部不生效（首次实测 h2 仍是 20px、margin 为 0）
- [x] 3.3 表格由渲染器 `table_open/table_close` 包一层 `.ai-chat__table`（`overflow-x:auto`），不再用 `display:block` 破坏表格布局（首次实测列被压成竖排）
- [x] 3.3 消息追加后把 `.doc-body` 滚到 `scrollHeight`（原 `scrollIntoView` 会让粘性输入区盖住最后一行），验证：Playwright 实测 `scrollTop == maxScroll`、最后一条气泡底边在输入区上方（816 < 841）

## 4. 验证与收口

- [x] 4.1 `cd frontend && npx vitest run tests/ai-assistant && npx vue-tsc --noEmit && node tests/check-style-gates.mjs` 全绿（92 passed / 0 error）
- [x] 4.2 `python -m run check` 通过（含 `bundle-budget`）
- [x] 4.3 真机截图确认：`## 范围与假设` 等标题、7 张表格、11 个列表项按 Markdown 呈现，气泡里不再出现字面量 `##`；用户消息仍按原文显示
