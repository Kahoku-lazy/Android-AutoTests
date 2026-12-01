## Why

Phase 1 已把模型目录抽成 `model_config`，但 Agent 配置仍是独立的 `AIRole` 目录，助手只能从下拉里选一条现成配置。产品要求改成：在新建/编辑助手的配置页里直接填写 Agent 字段，只有模型配置保留下拉；运营不再维护全局 Agent 配置页。继续保留 `AIRole` 会让“配置在哪”继续分裂，也无法让作者按助手粒度调整提示词与类型。

## What Changes

- **BREAKING**：`AIAssistant` 新增 `system_prompt`、`agent_kind`、`model_config` 外键；删除 `role_id`。
- **BREAKING**：删除 `AIRole`、`AIRoleKind` 两张表与 `/api/ai/roles/` CRUD；Agent 配置不再是全局资产。
- 助手表单从「选一条 Agent 配置」改为 Agent 字段组：系统提示词（textarea + Markdown 上传）、类型（radio）、模型配置（下拉，仅 chat、按名单过滤）。工具域保持现状。
- 助手卡片不再显示 Agent 配置名，改显示模型名与类型标签。
- 发布、工作流解析、对话快照、评测改为直接读助手字段，不再查 `AIRole`。
- 删除运营 `/ops/agents` 页面、路由、侧栏项与相关测试；运营只保留用户管理与模型配置。
- 仪表盘运营概览去掉「Agent配置」计数与卡片。
- 一次性数据迁移：把每条助手对应 `AIRole` 的 `model_config_id`、`system_prompt`、类型复制到助手，随后删除 `AIRole` / `AIRoleKind`。
- Phase 1 已落地的模型目录、模型使用名单、`/api/ai/model-options/` 不变。

## 关联文档

无 PRD。需求来源为本轮对话中的助手表单截图与文字要求；Phase 1 变更 `extract-model-config-module` 已落地。

## Capabilities

### New Capabilities

- `assistant-agent-config`: 助手自身持有 Agent 字段（提示词、类型、模型）与表单/发布校验，模型下拉按使用名单过滤。

### Modified Capabilities

- `ai-assistant-card`: 名片字段、卡片展示、配置表单字段顺序与发布前置校验从 Agent 引用改为助手自身字段。
- `assistant-release`: 发布冻结与存在性校验改为检查助手自身的模型与提示词，不再校验 `AIRole`。
- `ai-assistant-test-chat`: 对话快照与运行名来源改为助手字段，不再引用 Agent 配置名。
- `ops-model-config`: 向量模型不得绑定“助手模型”而不是“Agent 配置”。
- `dashboard-ops-overview`: 运营概览从三组计数/三张卡改为用户与模型两组/两张卡。
- `frontend-sidebar-nav`: 运营分组移除「Agent 配置」入口。
- `workflow-orchestration-kinds`: 运行前置校验改为助手或其模型配置缺失即失败。
- `assistant-bound-sop`: 步骤前置校验改为助手/模型配置缺失即失败。

### Removed Capabilities

- `ai-role-registry`: `AIRole` 独立角色注册表不再存在。
- `ops-agent-config`: 运营 Agent 配置页不再存在。

## Impact

- 后端：`ai_assistant` 删 `AIRole` / `AIRoleKind` 模型、服务、视图、路由、admin 与迁移 state；`AIAssistant` 加字段；发布/工作流/对话/评测改读助手字段；`dashboard` 去掉 agents 计数。
- 前端：`ai-assistant` 配置弹窗与卡片改造；`ops-console` 删 Agent 页、路由、侧栏与相关组件/类型/API；仪表盘去掉 Agent 卡。
- 迁移：新增字段 → 从 `AIRole`/`AIRoleKind` 回填 → 删除 `role_id` → 删除两张表；需数据预检与演练。
- 规格/测试/文档：退役 `ai-role-registry`、`ops-agent-config`；更新助手、发布、对话、模型页、仪表盘、侧栏、工作流规格；测试迁移到助手字段。
- 依赖方向：`ai_assistant` 不再有 Agent 配置这一层；`model_config` 边界不变。
