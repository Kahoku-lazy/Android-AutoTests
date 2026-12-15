## 1. P0：字段样式作用域止血

- [x] 1.1 把 `frontend/src/modules/ai-assistant/editor-form.css` 的选择器从 `.ai-assistant-page .assistant-*` 改为模块内 `.assistant-form .assistant-*`，并在 `AssistantEditor/AssistantForm` 与 `SopWorkflowEditor` 根元素加 `assistant-form` 类；确保直达配置页与工作流弹窗都能加载到该样式表。验证：`npm run lint:styles` 通过，且工作流弹窗内输入/下拉不再退回原生样式。
- [x] 1.2 `AssistantSkillsPicker.vue` 把空的技能分组收敛为一行说明（不渲染只有「暂无技能」的分组），勾选逻辑与 `toSkillSelection` 不变。验证：技能目录只有 `platform/device-management` 时页面只显示一组技能卡片与一行空组说明。

## 2. 配置页与表单改造

- [x] 2.1 将 `AssistantEditor.vue` 改造为 `AssistantForm.vue`：三段式结构（身份 / 系统提示词 / 工具与技能），Agent 类型与预设改 `ControlSeg`，模型与基础工具域改 `ControlSelect`，系统提示词加高并保留上传 Markdown，加入行数/字数与页内放大编辑；保留现有表单状态、catalog 加载、头像处理、校验与 `save()` / `remove()` 逻辑，并暴露 `saving` / `deleting` / `dirty`。验证：`npm run typecheck` 通过，现有 `assistant-editor.spec.ts` 迁移后覆盖保存 payload 与删除占用校验。
- [x] 2.2 新建 `AssistantConfigPage.vue`：页面壳（`WorkbenchHeader` + `WorkbenchCrumbs` 返回 `/ai-assistant?mode=config`）、按路由参数从 `listAssistants()` 取数、骨架 / `ErrorState` 重试 / 找不到 `EmptyState` 加回配置模式入口、左栏名片预览与锚点、右栏三段 `.doc-section`、底部 sticky 动作条（删除只在编辑态且仅作者可见，保存/取消）。验证：直接打开、刷新、找不到 ID 三种路径呈现正确状态。
- [x] 2.3 在 `frontend/src/modules/ai-assistant/routes.ts` 增加 `/ai-assistant/assistants/new` 与 `/ai-assistant/assistants/:assistantId` 两条路由；`index.vue` 的「新建助手」「配置」改为 `router.push`，移除助手的 `FormDialog` / `AssistantEditor` 挂载与相关状态。验证：`npm run lint:overlay`、`npm run typecheck` 通过，配置模式点入口进入配置页而非弹窗。
- [x] 2.4 配置页补未保存守卫：表单 `dirty` 快照比较 + `useUnsavedChanges` + `onBeforeRouteLeave` + `beforeunload`，离开与返回都经 `confirmDecision` 确认；保存/删除成功先清 dirty 再跳转 `/ai-assistant?mode=config`。验证：有改动点返回配置弹确认、取消停留在页且输入保留；保存成功回列表不触发确认。
- [x] 2.5 配置页样式与响应式收口：左栏 sticky、右栏三段布局、≤1000px 左栏折叠到内容上方、两列字段退单列、动作条 sticky；颜色/间距/尺寸全部取现有令牌，配置页与表单控件用实线描边（不复制颜料片虚线），白纸底与 `--assistant-marker*` 沿用模块令牌。验证：`npm run lint:styles` 通过，窄屏与宽屏截图检查无溢出、无白缝、选中态可分辨。
- [x] 2.6 保存成功后列表刷新并反映新值；删除被工作流占用时错误点名不变；编辑预填既有字段（含技能）。验证：人工走通新建、编辑、删除占用、取消删除四条路径并对照现有 `assistant-editor.spec.ts`。

## 3. 测试与门禁

- [x] 3.1 更新/迁移 `frontend/tests/ai-assistant/p0/assistant-editor.spec.ts` 以匹配新表单结构（字段首项为头像、身份段顺序、空技能组收敛、type/preset 分段、保存 payload 与删除占用/取消删除）；`editor-form.spec.ts` 保持不变。验证：`npm test` 中 ai-assistant 相关用例全部通过。
- [x] 3.2 为配置页补齐路由与回退/未保存守卫相关的可测断言（或在组件测试中覆盖），并确认 `SopWorkflowEditor` 的既有测试仍通过。验证：`npm test` 通过。
- [x] 3.3 同步检查 `.agents/docs/` 与模块说明中是否还有「助手配置弹窗」的过期描述并更新；确保不恢复 `/ai-assistant/agents`、`/ai-assistant/agent/:id`。验证：检索无过期描述，路由表中只有新路径。
- [x] 3.4 跑前端门禁与平台门禁：`cd frontend && npm run lint:styles && npm run typecheck && npm test`，以及仓库根目录 `python -m run check`。验证：全部通过，且 `git status --porcelain frontend` 只包含本变更涉及的文件。
- [x] 3.5 人工验收助手配置页：旧弹窗不再出现，提示词上传/字数/放大可用，技能空组收敛，返回与未保存确认可用，工作流弹窗外观恢复。验证：按 `ai-assistant-config-page` 规格逐条走查。
