# ai-assistant · 对话页、对话栏与运行日志

> 归属模块：`frontend/src/modules/ai-assistant` ｜ 类型：模块功能开发说明
> 代码真相源：`frontend/src/modules/ai-assistant/chat.vue`、`components/AssistantLanePanel.vue`、`components/ThreadLogPanel.vue`、`helpers/time-label.ts`、`api/assistants.ts`
> 上级约束：根 `AGENTS.md`、`frontend/AGENTS.md` ｜ 模块索引：`frontend/AGENTS.md`

## UI 布局（对话页与运行日志）

- 对话页页头用 `WorkbenchHeader`，助手名从路由 `query.name` 带入（`openChat` 负责带），不为此多打一次列表请求。
- 页头**不放动作按钮**：「‹ 返回助手」在 `.doc-body` 顶部工具条。左栏与对话区之间的纵向虚线由 `AssistantLanePanel.vue` 自己声明（拉满整列高度；落在两栏间距中线，与面板右边框留 12px，不贴边）。
- 对话栏：`✎` 就地改名（Enter 提交 / Esc 取消 / 失焦提交）、`✕` 删除（`ElMessageBox` 二次确认）。改名走 `PATCH /ai/assistants/threads/{id}/`，删除走 `POST /ai/assistants/threads/{id}/delete/`；取消仍是 `DELETE /ai/assistants/threads/{id}/`，**不要**把三者混用。
- 当前栏的唯一选中信号是**浅蓝填充 + 2px 墨框**；「新建对话」用 `DoodleBtn tone="teal"`。
- 运行日志入口是工具条那个「日志」按钮（已开再点收起）。日志卡住在**左栏、对话栏下面**（`AssistantLanePanel` 的默认插槽），与「这一栏」同列；展开时 `.ai-chat__body` 挂 `is-logs-open`，左栏 `240px → clamp(320px, 30%, 420px)`、聊天列相应收窄，收起回 240px。
- **不要**把日志卡塞进 `.ai-chat__body` 当第三个网格子项（会把对话区挤进 240px 左栏，整页变形），也**不要**塞回对话区消息流里（会把消息往下顶、右侧空出一大片）。日志卡列表自身不滚，多了由 `.doc-body` 滚。切栏时日志属于「当前栏」，跟消息一起清掉、面板开着就按新栏重取。
- 日志面板三态用共享件（`SkeletonCard` variant="list" / `ErrorState` 可重试 / `EmptyState`），进行中的一轮只显示「还在写」且不可点、不显示时间。
- 日志卡是**一轮一张**：`1.5px` 虚线（该助手笔色 70% + 纸色）+ 顶部居中胶带 + `4px 4px` 硬影 + `--app-radius-md` + 白卡底，**0° 不倾斜**（需求方指定，参考图见 doodle-craft `assistant-marker-card.md` §5.2）；卡内首行时间 + 一句话结果，右侧「查看 / 还在写」。
- 时间只有一个来源：后端消息的 `created_at`（本地 ISO，带 `+08:00`）。气泡时刻 `HH:mm` 用 `helpers/time-label.ts` 的 `clockLabel` 只取墙上时间、**不换算时区**；日志卡用 `logCardTime`（缺 `created_at` 才回落报告编号）。
- **列宽**：用户气泡沿用 `72ch` 上限并按内容收缩，助手气泡 `max-width: 100%` —— 用例文档式的长回复（标题 + 表格）要占满对话列，别把右侧空出来；短回复仍是内容宽度，不会拉成整行。改这里时同时看 `.ai-chat__row--assistant .ai-chat__bubble-wrap` 与 `.ai-chat__bubble-wrap` 两处。

## 输入区（多行、附件、失败反馈）

代码真相源：`components/ChatComposer.vue`、`helpers/composer.ts`、`chat.vue` 的 `send()` / `pickFiles()` / `removePending()`。

- 输入是 **`<textarea>` 多行框**：`Enter` 只换行，`Ctrl+Enter`（macOS `⌘+Enter`）发送，点「发送」也发送。键位判定在 `helpers/composer.ts` 的 `shouldSendOnKey`，组件只做事件绑定。高度由 `input` 事件量 `scrollHeight` 自适应，上限 `COMPOSER_MAX_HEIGHT`（200px）后框内滚动。
- 发送闸门集中在 `canSubmit`：空文本且无待发附件、本轮运行中、助手是草稿、正在上传——四种情况发送钮不可用；占位提示由 `composerHint` 给（草稿 / 运行中 / 默认键位提示）。
- **失败可见**：`send()` 先发后清——接口失败时 `ElMessage.error(formatApiError(...))` 并把文本与待发附件留在原地；只有成功才清空。**禁止**回到「先清空再发送」的写法。
- 草稿助手：挂载时 `getAssistant()` 读一次名片，`release_state !== "published"` 时对话区上方常驻提示并禁用发送；`GET /ai/assistants/<id>/` 对非作者本就 404，取不到就不提示（非作者也进不来草稿栏）。
- 附件：选文件 → 按 `attachmentRejectReason`（类型 / 20MB / 最多 5 个）本地先拦 → `POST .../threads/<id>/attachments/` 上传，待发 chips 由 `chat.vue` 持有；`✕` 走 `DELETE .../attachments/<id>/`；切栏时把上一栏的待发附件一并删掉（`discardPending`）。
- 已发送的附件在气泡下方渲染：文档显示文件名 + 体积，图片显示 `thumb` 缩略图并附一句「图片内容不会传给模型」——这句话是**能力边界声明**，不要删。
- 输入框、附件按钮、发送钮都是**实线**；虚线只留在左栏面板与日志卡（见 `ai_assistant_style_and_redlines.md`）。

## 消息渲染（Markdown）

- **只有助手回复**按 Markdown 渲染：`helpers/markdown.ts` 里的 `markdown-it` 单例（`html:false` / `linkify:true` / `breaks:true`），模板上 `item.role === "assistant"` 走 `v-html="renderMarkdown(item.content)"`，用户自己发的句子仍是插值 + `pre-wrap`（见 design D2：不把用户输入的 `#`、`-` 解释成格式）。
- `html:false` 是安全前提：消息里的原始 HTML 一律按文本转义，因此**不需要**再挂 DOMPurify；`link_open` 规则统一补 `target="_blank"` 与 `rel="noopener noreferrer"`，`javascript:` 之类的协议由 `markdown-it` 默认 `validateLink` 丢弃。**不要**把 `html` 打开。
- 排版在 `chat-markdown.css`（**不带 `scoped`**）：`.ai-chat__bubble--md` 下的 `h1/h2` 用 `--app-size-xl`、`h3+` 用 `--app-size-sm`、正文 20；`code/pre` 用 `--font-mono` + `--app-bg-subtle` + 1px 实线；表格外层包 `.ai-chat__table`（`overflow-x:auto`，由渲染器的 `table_open/table_close` 规则产出），宽表只在气泡内横滚，不撑破对话区；引用 4px 左实线。
  **为什么单独一个非 scoped 样式表**：`v-html` 生成出来的 `h2/table/li` 没有 Vue 的 `data-v-*` 属性，写在 `chat.style.css`（scoped）里的 `.ai-chat__bubble--md h2` 全部不生效；容器本身的 `white-space: normal` 仍留在 scoped 那份里（它匹配的是模板元素）。
- 消息追加后滚动的是 `.doc-body`（不是窗口），滚到 `scrollHeight` 让最后一条完整落在输入区上方；不要再用 `scrollIntoView({block:"end"})`——粘性输入区会盖住最后一行。
- 新依赖 `markdown-it` 只被对话页懒加载分块使用；`bundle-budgets.json` 的 `total_js_kb` 预算仍然是硬门禁。
