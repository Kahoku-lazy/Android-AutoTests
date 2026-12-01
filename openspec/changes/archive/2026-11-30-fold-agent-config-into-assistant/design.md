## Context

Phase 1 已把模型目录抽成 `model_config`，模型选择面在 `ai_assistant` 的 `/api/ai/model-options/`。但 Agent 配置仍是独立的 `AIRole` / `AIRoleKind` 目录，助手名片只存 `role_id`，配置弹窗是一个 Agent 下拉。产品要求把 Agent 字段放进助手配置页，只有模型保留下拉。

## Goals / Non-Goals

**Goals:**

- 把 `AIRole` / `AIRoleKind` 折叠进 `AIAssistant`：`system_prompt`、`agent_kind`、`model_config` 成为助手字段。
- 助手配置表单改成 Agent 字段组；模型是其中唯一的下拉。
- 发布、工作流、对话、评测改为直接读助手字段，不再查 `AIRole`。
- 删除运营 Agent 页、侧栏入口、仪表盘 Agent 卡与相关测试。
- 数据迁移可重复、可预检、可回退。

**Non-Goals:**

- 不改模型目录、模型使用名单与 `/api/ai/model-options/` 的 Phase 1 契约。
- 不引入新的共享 Agent 模板或“从模板创建助手”。
- 不改工具域控件形态（除删除 Agent 下拉外）。
- 不改变工作流编排种类与任务执行链。

## Decisions

### 决策 1：助手是 Agent 配置的唯一聚合根

`AIAssistant` 直接持有 `system_prompt`、`agent_kind`、`model_config`。`AIRole`、`AIRoleKind` 删除。历史 `AIAssistant.role_id` 在回填后删除。

**理由**：Agent 配置不再共享，保留独立表只会多一次 join、多一层选择；助手创建/编辑/发布/运行都围绕同一张表，语义最简单。

**备选**：保留 `AIRole` 作为 1:1 详情表。迁移容易，但仍有两张表与一层间接，且“Agent 配置在哪”依旧分裂，放弃。

### 决策 2：模型配置用外键，删除由目录保护

`AIAssistant.model_config` 是 `ForeignKey("model_config.AIModelConfig", on_delete=PROTECT)`。模型目录删除助手引用的模型时，`ProtectedError` 会阻止删除；`model_config` 不需要 import `ai_assistant`。

**理由**：与 Phase 1 的删除保护一致；模型被助手引用时不能删。

### 决策 3：回填按“助手 → 原 role”复制，缺失即降级

数据迁移逐条助手读取 `role_id`：

- 找到 `AIRole`：复制 `model_config_id`、`system_prompt`，并从 `AIRoleKind` 复制唯一的 `kind`。
- 找不到：`model_config` 留空、`system_prompt` 为空、`agent_kind` 为空，`release_state` 回 `draft`。
- 已发布但模型缺失的助手也回 `draft`，让作者补配置，MUST NOT 冻结空模型。

**理由**：避免迁移因历史脏数据整批失败；把不可运行状态显式暴露出来。

### 决策 4：表单字段顺序与控件

头像 → 名称 → 系统提示词 → 类型（radio）→ 模型配置（select）→ 工具域。系统提示词是多行文本，支持上传 Markdown；模型下拉只列 `chat`，普通作者按名单过滤，运营/超管全量。

**理由**：满足“只有模型是下拉”；类型用 radio 保留评测按类型筛助手的能力；提示词上传复用运营 Agent 页已有逻辑。

### 决策 5：发布/运行/快照统一读助手字段

- `publish_assistant` / `publish_workflow`：校验助手 `model_config` 存在且为 chat。
- `_release_payload_for_assistant`：从助手字段生成 payload；不再写 `role_id`。
- `sop_workflows._resolve_side`、`assistant_threads._snapshot_for`：从助手字段 + `model_config.api` 组装绑定。
- `eval_scores` 的 `prompt_quality`：使用助手 `system_prompt`；`eval_suite` 按 `agent_kind` 筛已发布助手。
- 历史 `AssistantRelease.payload` 中的 `role_id` 保留为历史 JSON，不再读取。

### 决策 6：运营面收敛

删除 `/ops/agents` 页面、路由、侧栏项、`agents.vue`、`OpsAgentKindTags`、`OpsPromptPreview`、`agent-form`、`OPS_AGENT_*`、`OpsAgent*` 类型与 API 函数。仪表盘运营概览从三张卡改为两张（用户、模型），`ops.agents` 删除。

**理由**：Agent 配置不再是全局资产，运营不再维护它；保留入口会误导用户。

## 模块防火墙自检

- 跨 App import：`ai_assistant` 只通过 `model_config.api` 读模型；`model_config` 不 import `ai_assistant`。
- 写操作：`AIAssistant` 的写仍在 `ai_assistant.api`；模型目录写仍在 `model_config.api`。
- 前端不直连数据库；仪表盘只读。
- 删除保护由 `AIAssistant.model_config` 的 `PROTECT` 外键承担，`model_config` 无反向依赖。

## Migration Plan

1. 数据预检：统计 `ai_assistants.role_id` 找不到 `ai_roles.role_id` 的数量；统计已发布但原 role 无模型的助手。
2. `AIAssistant` 加 `system_prompt`（默认空）、`agent_kind`（空）、`model_config`（可空外键）。
3. 数据迁移：按 `role_id` 回填；缺失/已发布无模型 → `release_state="draft"`。
4. 删除 `AIAssistant.role_id`。
5. 删除 `AIRoleKind`、`AIRole` 表。
6. 代码切换：助手 CRUD、发布、工作流、对话、评测、仪表盘、前端。
7. 演练：复制库 / 备份 → `migrate --plan` → `migrate` → `makemigrations --check` → 反演/回滚。

**回退**：迁移前备份数据库；反向迁移可从助手字段重建 `AIRole`，但 `role_id`/名称会重新生成，属有损回退；优先用备份还原。

## Risks / Trade-offs

- **历史助手找不到 role** → 迁移留空并回草稿；预检先量化，必要时人工补模型。
- **已发布助手无模型** → 回草稿；发布校验兜底，避免空模型版本。
- **历史 release payload 的 role_id** → 保留但不再读取；解析只认系统提示词/模型字段。
- **评测按 kind 筛助手** → `agent_kind` 允许为空；空类型不进 verifier 池，评测可能少候选，需在 UI 提示。
- **前端表单测试** → 需要更新 `AssistantEditor` 与卡片断言，避免继续断言 Agent 下拉。
- **运营页删除的连锁** → 侧栏、仪表盘、路由、测试、文档一次性同步，避免残留死链。
