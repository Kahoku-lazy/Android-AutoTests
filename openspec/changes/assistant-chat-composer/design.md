## Context

见 proposal.md - Why。当前实现的事实（读代码得到，不是推测）：

- 发送走 `POST /api/ai/assistants/threads/<thread_id>/`，服务端在 `send_message()` 里用 `_snapshot_for(card)` 冻结名片；名片是草稿时抛 `AssistantRoleMissingError`，接口返回 409 `{"status":false,"message":"助手尚未发布"}`（实测本机日志 `POST ... 409 47`，47 = 该信封字节数）。
- 前端 `chat.vue` 的 `send()` 先 `draft.value = ""` 再 `await sendThread(...)`，没有 try/catch：失败即 unhandled rejection，页面无提示、输入已清空。
- 输入是单行 `<input>`，`@submit.prevent="send"`，回车即发送。
- 消息表 `ai_assistant_messages` 只有 `role/content/report_id/created_at`，没有任何附件概念；对话卷宗与 `task_list` 的任务附件（`store_flat_upload`，7 天清理）互不相干。
- 平台模型目录现有 chat 模型（deepseek-flash / deepseek-v4-pro / grok-4.7 / qwen4-max）全按文本链路在用，没有已验证的视觉输入；对话轮次把它们以 `UserMsg(name="user", content=<str>)` 交给 AgentScope。
- 文档文本抽取（docx/pdf → Markdown）目前只存在于 `backend/apps/task_list/attachments.py`，属另一个 App 的内部实现，不能直接 import。

## Goals / Non-Goals

- Goals：发送失败有可见反馈且不丢草稿；输入框可多行；对话能带图片与文档，且文档内容真的进入本轮上下文；附件随栏持久化、随栏删除。
- Non-Goals：不做视觉输入（不换模型、不改 Msg 内容块）；不做附件预览大图/下载器；不做粘贴上传与拖拽上传；不改 SOP/工作流与任务附件链路；不改计费口径。

## Decisions

### D1 输入框：抽 `ChatComposer.vue`，Enter 换行 / Ctrl+Enter 发送

`chat.vue` 已 262 行，再塞上传与多行会顶到 500 行上限（doodle-craft 硬规则 15）。把输入区整体抽成 `components/ChatComposer.vue`：它只渲染 textarea、附件入口、待发附件 chips、发送/取消按钮，并把「文本变化 / 选文件 / 发送 / 移除附件 / 取消」以事件抛出；文本与待发附件由 `chat.vue` 持有（失败时才能原样保留）。

高度自适应用 `input` 事件里量 `scrollHeight` 设 `style.height`，上限 `--app-space-*` 之外的 200px 常量写进样式（`max-height` 同值 + `overflow-y:auto`），比 CSS `field-sizing: content` 兼容面大（本项目 Chromium 基线未锁）。

按键判定下沉到 `helpers/composer.ts` 的纯函数（`shouldSendOnKey`），便于 vitest 直接覆盖，不依赖 DOM。

**备选**：Enter 发送、Shift+Enter 换行（主流聊天习惯）。否决：需求方明确要「回车换行」，且中文输入法下回车发送容易误触。

### D2 失败反馈：显式 try/catch + 输入回填 + 草稿横幅

`send()` 改为：先记下要发的文本与附件 → 调接口 → 成功才清空；任何异常 `ElMessage.error(formatApiError(...))` 并把文本与附件留在原地。同时 `chat.vue` 挂载时读一次名片（`GET /ai/assistants/<id>/`）：`release_state !== "published"` 时在对话区上方显示常驻提示并禁用发送，附「回助手页发布」按钮。

**为什么不自动发布**：发布 = 冻结一个可被他人使用的版本，属于作者的显式动作，平台不应替用户做。

### D3 附件模型：一张新表 + 磁盘目录 + 缩略图 base64

新增 `AIAssistantAttachment(thread FK, message FK null, name, kind, size, stored_name, text, thumb, created_at)`。

- 上传即落库、`message` 为空 = 「待发」；发送时把本次用到的行挂到消息上。
- 已发送的附件行不可再被别处引用；跨栏引用按「不存在」处理（404）。
- 文件落 `MEDIA_ROOT/assistant_threads/<thread_id>/<uuid>_<safe name>`，删除对话栏时整目录删除（尽力而为，失败只记日志，不阻塞删栏）。
- 图片缩略图按 320px 长边、JPEG q60 生成，`≤24KB` base64 存 `thumb` 字段，前端拼 `data:image/jpeg;base64,` 直接显示。**不新增带鉴权的图片下载端点**：`<img>` 无法带 Bearer 头，走 ticket 换 URL 会给对话页再加一套票据机制，收益不抵成本。原图仍留在磁盘 `stored_name` 上，后续要做「查看原图」再加受鉴权的下载接口。
- 为什么不用 `task_list` 的任务附件：那套是扁平目录 + 7 天清理 + 任务生命周期，对话附件要跟随对话栏长期存在，语义不同。

### D4 送进模型的输入：正文 + 附件段，带预算

`build_turn_input(text, attachments)`：正文在前，后接 `--- 附件 ---` 段。

- 文档：`### <文件名>（文档，<体积>）` + 解析文本，单份截断 12000 字，全部附件合计预算 30000 字；超预算的附件只留标题 + 「内容已截断，请让用户补充要点」。
- 图片：`### <文件名>（图片，未提供内容）`，并写明「当前模型看不到图片内容，不要臆测」。
- 正文为空：用「（见附件）」占位，避免空 `UserMsg`。

预算常量集中在服务层，不散落到视图。用户气泡里仍只显示用户输入的文本与附件 chips，不显示拼好的提示词——那是运行日志的职责。

### D5 文档文本抽取下沉到 `backend/shared/doc_text.py`

把 `task_list/attachments.py` 里的 `convert_with_markitdown` / docx / pdf 兜底搬到 `backend/shared/doc_text.py`（新增 `extract_document_text(filename, content)`），`task_list.attachments` 改为调用它但保留自己的扩展名白名单与错误文案；`ai_assistant` 用同一函数，自己定允许集合（加了 txt/json/csv）。

**备选**：在 `ai_assistant` 里复制一份解析代码。否决：仓库刚在 `retire-engines-agents` 收口过两套克隆实现，再复制一份等于重开这个坑。**备选**：直接 import `task_list.attachments`。否决：违反 `backend/AGENTS.md` §1.2「严禁跨 App 内部实现 import」。

### D6 老前端兼容

`attachment_ids` 缺省按空数组处理；消息详情新增 `attachments` 字段（老前端忽略）。不删改既有字段，不改既有 409/404 语义。

## Risks / Trade-offs

- [附件文本进提示词，token 成本上升甚至打爆上下文] → 单份 12000 字、总 30000 字双预算 + 显式截断说明；日志里能看到实际输入。
- [用户以为模型看过图片] → 页面与模型输入双向写明「看不到图片内容」，不提供虚假能力。
- [20MB 文件读进内存] → 先校验 `size` 再读；超限直接 400，不落盘。
- [缩略图 base64 撑大轮询响应] → 320px / ≤24KB，且只有图片消息带 `thumb`；文档消息不带宽字段。
- [删除对话栏时磁盘清理失败] → 只记日志，DB 级联保证消息与附件行消失；残留文件由后续清理脚本兜底（不阻塞用户操作）。
- [把解析逻辑搬到 shared 会动到任务上传] → 保留 `task_list.attachments.parse_document_bytes` 的签名与文案，跑 `tests/task` 全量回归确认行为不变。

## Migration Plan

1. 迁移新增 `ai_assistant_attachments` 表（无回填，历史消息 `attachments` 为空数组）。
2. 上线顺序无要求：接口是新增的，老前端不传 `attachment_ids` 行为不变。
3. 回滚：`git revert` 提交 + `migrate ai_assistant <上一个版本>`；磁盘目录 `MEDIA_ROOT/assistant_threads/` 可整目录删除。

## Open Questions

无。
