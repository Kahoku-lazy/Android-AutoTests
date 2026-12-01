## 1. 规格与方案

- [x] 1.1 四件产物齐备且 `openspec validate assistant-chat-composer --strict` 通过（实测：`is valid`）

## 2. 后端：文档抽取下沉

- [x] 2.1 新增 `backend/shared/doc_text.py`（`extract_document_text`：md/txt/yaml/json/csv 直读 UTF-8；docx/pdf 走 markitdown + 本地兜底），验证：`tests/task` 110 项全绿
- [x] 2.2 `task_list/attachments.py` 改为复用 shared 实现，保留原有扩展名白名单、错误文案与函数签名，验证：`tests/task` 与 `tests/ai_assistant` 合并跑 110 passed

## 3. 后端：附件表与接口

- [x] 3.1 `AIAssistantAttachment` 模型 + 迁移 `0095_assistant_attachment`，验证：`makemigrations --check` 显示 `No changes detected`、`migrate ai_assistant` 应用成功
- [x] 3.2 服务层：保存/删除附件文件、类型与体积校验、图片缩略图、解析文档文本、按对话栏清理目录；验证：灰盒用例断言落库字段与磁盘文件存在
- [x] 3.3 `POST /api/ai/assistants/threads/<thread_id>/attachments/` 与 `DELETE .../attachments/<attachment_id>/`，验证：灰盒用例上传 md 返回 201 且行归属该栏；`.exe` 返回 400；已发送附件再删返回 404
- [x] 3.4 发送接口接收 `attachment_ids`，校验归属与未发送，挂到用户消息；`build_turn_input` 拼接附件段（单份 12000 字、总 30000 字预算），验证：灰盒用例断言消息 `attachments` 与 `build_turn_input` 输出含需求正文
- [x] 3.5 消息详情返回 `attachments`（id/name/kind/size/thumb），删除对话栏时级联删附件与目录，验证：灰盒用例重新读取仍有附件；删栏后行与文件都不存在

## 4. 前端：输入区与附件

- [x] 4.1 `types.ts` 增加 `ThreadAttachment`，`api/assistants.ts` 增加 `getAssistant` / `uploadThreadAttachment` / `deleteThreadAttachment`，`sendThread` 接受附件编号，验证：`npx vue-tsc --noEmit` 通过
- [x] 4.2 `helpers/composer.ts`：键位判定（Enter 换行、Ctrl/⌘+Enter 发送）、附件类型/数量/体积校验、体积格式化，验证：`npx vitest run tests/ai-assistant` 86 passed
- [x] 4.3 新增 `components/ChatComposer.vue`（多行 textarea 自适应增高、附件入口与待发 chips、发送/取消），验证：`node tests/check-style-gates.mjs` 通过（无虚线、无字面量字号）
- [x] 4.4 `chat.vue` 接入：发送失败 `ElMessage.error` + 文本与附件保留；草稿助手常驻提示并禁用发送；气泡展示附件 chips 与图片缩略图，验证：Playwright 实机跑通「多行输入不发送、上传 md 出现 chip、✕ 移除、Ctrl+Enter 失败后 toast + 草稿保留」，并有一张带附件的界面截图

## 5. 验证与收口

- [x] 5.1 `python -m pytest -c tests/pytest.ini tests/ai_assistant tests/task -q` → 110 passed
- [x] 5.2 `cd frontend && npx vitest run tests/ai-assistant && npx vue-tsc --noEmit && node tests/check-style-gates.mjs` → 全绿
- [x] 5.3 `python -m run check` → 阻塞项 30/30 通过
- [x] 5.4 更新模块文档：`.agents/docs/frontend/ai_assistant/ai_assistant_chat_thread_and_log_panel.md` 增「输入区（多行、附件、失败反馈）」；`.agents/docs/apps/ai_assistant/ai_assistant_agent_config_and_cards.md` 增「对话附件」口径
