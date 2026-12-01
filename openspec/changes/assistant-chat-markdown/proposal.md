## Why

对话页的助手回复是用例文档式的 Markdown（`## 范围与假设`、`- ` 列表、表格、代码块），现在整段按纯文本塞进气泡：`##`、`-`、`|` 原样显示，层级和列表都看不出来，长回复只能靠眼睛找段落。平台已有「助手回复是 Markdown」这个事实，界面上却没有兑现。

## What Changes

- 助手回复的气泡按 Markdown 渲染（标题、列表、表格、代码块、引用、行内代码、链接）；用户自己输入的句子保持纯文本（只保留换行），避免把用户输入的 `#` / `-` 误当格式。
- 渲染关闭原始 HTML（`html: false`），只允许 Markdown 语法本身；链接统一新窗口打开并带 `rel="noopener noreferrer"`。
- 气泡内的排版按主题三档字号与令牌落地：标题 24 / 20，正文 20，代码用等宽字体，表格横向可滚。
- 不引入服务端渲染、不动消息存储格式、不改发送链路。

## 关联文档

无独立 PRD 编号。依据本轮对话（截图：助手回复里 `## 范围与假设` 等 Markdown 原样显示）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `ai-assistant-test-chat`：新增「助手回复按 Markdown 渲染」需求；既有「每条消息带时间」「输入区多行」等口径不变。

## Impact

- 前端：新增依赖 `markdown-it`（含 `@types/markdown-it`，仅对话页这个懒加载分块消费）；新增 `helpers/markdown.ts`；`chat.vue` 助手气泡改用 `v-html` 渲染；`chat.style.css` 增加气泡内 Markdown 排版。
- 后端：无改动。
- 数据：无迁移。
- 安全：渲染器禁用原始 HTML；链接强制 `target=_blank` + `noopener noreferrer`。
- 体积：`markdown-it` gzip 后约 35KB，只进对话页分块，仍低于 `bundle-budgets.json` 的 `total_js_kb` 预算。
- 测试：前端 vitest 覆盖标题/列表/表格/代码渲染、原始 HTML 转义、`javascript:` 链接被拦。
