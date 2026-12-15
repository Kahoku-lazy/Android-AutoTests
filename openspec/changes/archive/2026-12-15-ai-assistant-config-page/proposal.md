## Why

平台助手的新建/编辑配置被塞进 520px 弹窗：表单字段样式因 `FormDialog` 的 `append-to-body` 脱离 `.ai-assistant-page` 祖先而整体失效，系统提示词只有 140px 高，技能目录与工具域又层层堆叠。把配置升级为独立 L2 配置页，才能承载长提示词与技能挑选，并让配置模式卡片回到清晰的「列表 → 详情」导航。

## What Changes

- 新增两条 L2 路由：`/ai-assistant/assistants/new` 与 `/ai-assistant/assistants/:assistantId`；配置模式的「配置」「新建助手」改为进入配置页，不再打开弹窗。
- 配置页采用左栏名片预览与分区锚点、右栏「身份 / 系统提示词 / 工具与技能」三段表单、底部 sticky 动作条；窄屏左栏折叠到内容上方。页面复用 `WorkbenchHeader`、`WorkbenchCrumbs`、`ControlSelect`、`ControlSeg`、`ControlSearch`、`DoodleBtn` 等既有共享件。
- 系统提示词成为主内容区：更大编辑区、上传 Markdown、行数与字数、页内放大编辑；上传后替换当前内容并可继续修改。
- 工具与技能分区表达：基础工具域与预设单列，技能以分组卡片勾选；空技能组合并成一行；说明「技能自带工具会自动挂载、重复只挂一次」。
- 删除助手移出保存按钮同排，单独放在危险操作区；保存成功后返回配置模式列表；未保存离开走 `useUnsavedChanges` + 确认框；加载/失败/找不到分别用骨架、错误态、空态加回退。
- 修复字段样式作用域 bug：把 `AssistantEditor`、`AssistantSkillsPicker`、`SopWorkflowEditor` 依赖的 `.ai-assistant-page` 后代样式收口到组件自身作用域，工作流弹窗同时恢复外观。
- 字段集合、保存 payload、校验规则、发布前置校验、模型名单过滤、revision 并发保护、作者权限与技能语义全部不变；不新增或修改后端接口。
- 同步修订既有规格中把助手配置固定为弹窗/特定字段顺序/特定控件的表述，并补充配置页导航回退。

## 关联文档

无关联 PRD。需求来源为需求方提供的助手配置弹窗截图，以及已审阅确认的方案 A（第「配置页」阶段方案）；本次只做载体与版式改造，不改变字段契约。

## Capabilities

### New Capabilities

- `ai-assistant-config-page`: 平台助手的新建/编辑 L2 配置页：路由与可见回退、三段式布局、系统提示词编辑区、工具与技能呈现、保存/删除/未保存守卫与窄屏适配。

### Modified Capabilities

- `ai-assistant-workbench`: 配置模式的新建/编辑入口从弹窗改为进入 L2 配置页；保留同页查询参数切换模式的约束，并明确配置页属于独立层级。
- `ai-assistant-card`: 卡片「配置」打开目标由弹窗改为配置页；配置表单的字段顺序按「身份 / 系统提示词 / 工具与技能」重排，类型改分段控件。
- `assistant-agent-config`: 配置表单的承载形态、字段分组与控件形态更新为配置页口径，Agent 字段集合与校验规则不变。
- `ai-assistant-marker-style`: 配置界面从弹窗改为页面后仍共用笔色语言，且配置页与表单控件使用实线描边。
- `frontend-l5-overlay`: 助手新建/编辑不再属于覆盖层模板的示例场景，覆盖层契约本身不变。
- `frontend-doodle-subpage-nav`: AI 深链场景补充助手配置页的可见回退：返回 `配置模式` 列表。

## Impact

| 面 | 影响 |
|---|---|
| 前端 | `frontend/src/modules/ai-assistant/`：`routes.ts`、`index.vue`、新增 `AssistantConfigPage.vue`、`AssistantEditor.vue` → `AssistantForm.vue`、`AssistantSkillsPicker.vue`、`editor-form.css`；连带 `SopWorkflowEditor.vue` 样式恢复 |
| 路由 | 新增 `/ai-assistant/assistants/new`、`/ai-assistant/assistants/:assistantId`；不恢复已下线的 `/ai-assistant/agents`、`/ai-assistant/agent/:id` |
| API / 后端 | 无改动；继续使用现有 `GET /ai/assistants/`、`POST/PATCH/DELETE /ai/assistants/` 与现有 FormData 字段 |
| 测试 | `frontend/tests/ai-assistant/p0/assistant-editor.spec.ts` 迁移为表单/配置页断言；`editor-form.spec.ts` 不变；新增路由、返回、未保存与技能空组相关单测（按仓库习惯） |
| 规格 / 文档 | 同步上述六项既有能力规格与一项新能力规格；`.agents/docs/` 如有涉及助手配置弹窗的描述一并更新 |
| 权限 / 运行 | 作者权限、发布校验、模型名单、revision 保护、运行与技能语义不变 |
