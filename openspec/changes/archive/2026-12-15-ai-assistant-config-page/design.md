## Context

现状代码事实（以代码为准）：

- `frontend/src/modules/ai-assistant/index.vue` 在配置模式用 `FormDialog` + `AssistantEditor` 承载新建/编辑助手，弹窗宽度取 `--comp-dialog-width-md`（520px）。
- `FormDialog` 以 `append-to-body` 挂到 body；`editor-form.css` 的字段样式全部以 `.ai-assistant-page .assistant-*` 为祖先选择器，弹窗内规则不成立，输入框/下拉/单选/多选退回原生样式（截图现象的直接原因）。`AssistantSkillsPicker` 与 `SopWorkflowEditor` 也依赖同一组类。
- `AssistantEditor.vue` 自己持有表单状态、`save()` / `remove()` / `saving` / `deleting`；数据来自 `helpers/editor-form.ts` 的 `blankForm` / `formFromCard` / `toToolSelection` / `toSkillSelection`，接口来自 `api/assistants.ts`；系统提示词为 8 行 textarea（`min-height: var(--px-140)`）；技能目录当前只有 `platform/device-management` 一个技能，`admin/` 与 `general/` 为空。
- 助手没有详情接口，列表接口 `GET /ai/assistants/` 返回完整 `AssistantCard`。`WorkbenchCrumbs` 的返回芯片靠右、祖先靠左；`AppSidebar` 的 `isActive` 用 `path.startsWith(path + "/")`，新子路由会自动高亮「平台助手」。
- 可用共享件：`WorkbenchHeader`、`WorkbenchCrumbs`、`DoodleBtn`、`ControlSelect`、`ControlSeg`、`ControlSearch`、`SkeletonCard`、`ErrorState`、`EmptyState`、`confirmDecision`、`useUnsavedChanges`。模块规则禁止恢复已下线的 `/ai-assistant/agents`、`/ai-assistant/agent/:id`。

## Goals / Non-Goals

**Goals:**

- 用独立 L2 配置页承载助手新建/编辑；三段式布局与系统提示词主内容区可读可编辑。
- 修复字段样式作用域，使配置页与仍用弹窗的工作流编辑器都恢复统一控件外观。
- 所有既有字段、校验、API、权限、revision 并发保护保持原行为。
- 保留配置模式与聊天模式的同页查询参数切换，只在新建/编辑这一点增加独立页层级。

**Non-Goals:**

- 不改后端、API、数据库或权限模型。
- 不改工作流编辑弹窗的形态与字段（只恢复其字段样式）。
- 不做技能目录管理后台、技能搜索（当前目录仅 1 项）、提示词版本历史与 Markdown 预览。
- 不恢复已下线路由，不改变聊天模式行为。

## Decisions

### 1. 独立 L2 路由而不是抽屉/弹窗

在 `modules/ai-assistant/routes.ts` 增加 `/ai-assistant/assistants/new` 与 `/ai-assistant/assistants/:assistantId`，页面组件为 `AssistantConfigPage.vue`。配置模式列表的 `openCreate` / `openEdit` 改为 `router.push`，移除助手使用的 `FormDialog` 与相关 ref。

- 理由：可不带上下文直接刷新/深链、可后退、可复用 `WorkbenchCrumbs` 回退；长提示词与技能目录可用页面滚动承载。
- 备选：抽屉（760px 仍偏窄、需页内 Tab 且隐藏校验）与修复宽弹窗（仍是弹窗层级、长表单滚动）已淘汰。
- 页面根元素沿用 `doc-page doc-page--fixed wb-shell ai-assistant-page ai-shell`；`WorkbenchHeader` 保持「平台助手」图标与标题，正文首行放 `WorkbenchCrumbs`，`back-to="/ai-assistant?mode=config"`，面包屑祖先含「平台助手 / 配置模式 / 当前助手名或新建助手」。白纸底与 `--assistant-marker*` 变量继续来自模块，不新增皮肤；配置页样式用实线（`doc-section` 等），不复制颜料片的虚线。

### 2. 页面壳与表单组件拆分

- 新增 `AssistantConfigPage.vue`：负责路由参数、`listAssistants()` 取数与按 ID 查找、加载骨架 / 错误重试 / 找不到空态、页面壳与回退、未保存守卫、底部动作条（删除只在编辑态且仅作者可见；取消/保存），以及保存成功后的 `router.push({ path: "/ai-assistant", query: { mode: "config" } })`。
- 将现有 `AssistantEditor.vue` 改造为 `AssistantForm.vue`：保留字段状态、catalog 加载、头像读取与上传、Markdown 读取、校验、`save()` / `remove()` 与 API 调用；通过 `expose` 暴露 `save`、`remove`、`saving`、`deleting`、`dirty`。页面通过 ref 调用，保持与现有测试的 `save/remove` 语义一致。
- 不新增额外的数据接口；编辑页从列表结果取 `AssistantCard`（找不到即空态）。`revision` 仍随 PATCH 提交。
- `dirty` 由表单在加载完成时记录快照（字段 + 头像选择/移除状态），与当前值比较；保存/删除成功后先置回未改再导航，避免离开守卫误触发。离开守卫在页面组件用 `useUnsavedChanges(() => dirty)` + `onBeforeRouteLeave` 调 `confirmDecision`，并对 `beforeunload` 做同等拦截；不跨模块导入 case-manager 的私有 composable。

### 3. 分段布局与控件选型

- 身份段：头像（首个字段，沿用现有 FileReader/上传与移除逻辑）、名称、Agent 类型、模型配置。类型与预设用 `ControlSeg`（单选互斥），模型与基础工具域用 `ControlSelect`；不使用新的私有控件皮肤。`ControlSeg` 的 `aria-pressed`/分组语义保留；模型下拉仍按现有名单只返回可用 chat 模型。
- 系统提示词段：多行 textarea 使用模块内令牌把最小高度提到约 340px；工具栏放「上传 Markdown」与「放大编辑」；「放大编辑」只切换本页 textarea 高度（页内展开，不做新覆盖层）；文本域旁显示行数与字数，随输入更新。
- 工具与技能段：基础工具域与预设单列/并排，预设保持 `v-if` 只在选了工具域后出现；技能卡片展示名称（等宽字体）、描述、附带工具数；当前目录只有 `platform` 有技能，`admin`/`general` 为空组，空组合并成一行说明；说明文字写明「技能会连同声明的工具一起挂载、重复只挂一次」。技能勾选与保存数据仍走 `toSkillSelection`。
- 左栏（桌面约 250–280px，sticky）放名片预览与三段锚点；右栏为三段 `.doc-section` 与底部 sticky 动作条。窄屏（约 ≤1000px）左栏折叠到内容上方，两列字段退为单列。动画遵循 `prefers-reduced-motion`。
- 左栏名片预览复用 `AssistantCard` 的视觉结构（图钉、头像/笔色圆、名称、模型与类型），不新增第二套卡片；跟随表单当前名称/类型显示，保留该助手的笔色。

### 4. 字段样式作用域修复（P0，可先行）

- 把 `editor-form.css` 的 `.ai-assistant-page .assistant-*` 选择器改为模块内稳定的表单作用域（如 `.assistant-form .assistant-*`），并在 `AssistantForm.vue` 与 `SopWorkflowEditor.vue` 根元素加 `assistant-form` 类。
- `editor-form.css` 在配置页直达时也必须被加载：把样式导入放到实际使用它的组件/页面（`AssistantForm.vue` 或配置页），同时保留工作流弹窗由 `index.vue` 加载；避免仅在 `index.vue` 导入而直达配置页时丢失样式。
- 修复后 `AssistantSkillsPicker`（在 `.assistant-form` 内）与工作流弹窗里的字段都使用同一套实线墨框控件；不引入全局裸类名（仍带 `assistant-` 前缀）。

### 5. 列表与详情的数据/状态约定

- 列表页继续用 `listAssistants()`；新页面只在编辑路由调用它并按 `route.params.assistantId` 匹配。加载中不渲染空态（骨架优先）；失败显示 `ErrorState` 可重试；未匹配显示 `EmptyState` 并给回配置模式按钮。
- 非作者沿用现有口径：写入口在列表与配置页都按 `useAuthUser().isAssistantAuthor` 隐藏；配置页的保存/删除只在作者时渲染，权限最终仍由后端 403 兜底。`/new` 对非作者不显示合法写路径，不新增前端权限拦截层。

## 模块防火墙自检

- 本次只改 `frontend/src/modules/ai-assistant/` 内文件，不涉及后端 App、数据库、跨 App import 或写操作；`modules/ai-assistant` 只复用 `shared/components` 与 `shared/composables`，不依赖其它业务模块。
- 不新增后端接口、不直接访问数据库、不改变模型配置与技能注册口径。

## Risks / Trade-offs

- [新增前端路由与模块规则「恢复旧路径须走 OpenSpec」冲突] → 使用全新的 `/assistants/*` 路径，且本次已通过 OpenSpec 立项；不触碰已下线路径。
- [样式作用域修复影响工作流弹窗] → 只把选择器从页面祖先改为表单作用域类，不改视觉取值；用工作流编辑器单测与页面快照核对。
- [未保存守卫拦截保存后的正常跳转] → 保存成功先将 dirty 置否再 `router.push`；离开确认取消时必须保持输入与页面不卸载。
- [非作者直达配置页] → 仅隐藏写动作并保留后端拒绝；不额外发明权限页面，避免扩大范围。
- [提示词字号/间距等视觉值写裸值触发 `lint:styles`] → 全部使用 `visual-materials.css` / `tokens.css` 已有令牌，必要时按登记规范补令牌；门禁 `npm run lint:styles`、`npm run typecheck` 验证。
- [技能目录当前仅 1 个，布局易只适配单卡] → 技能卡片用可换行网格与长描述换行规则，空组收敛；搜索延后到目录变大后另提。
