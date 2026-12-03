## Why

`openspec/specs/agent-harness/spec.md` 的 Purpose 与一条 MUST 指向 3 份**不存在**的文档：`.agents/docs/engines/ae_harness/ae_harness_overview.md`、`.agents/docs/engines/backend_bridge/backend_bridge_role_assembly.md`（这两份所在的 `.agents/docs/engines/` 目录从未落地），以及 `dev_docs/ARCH_PRD/GUIDE-创建Agent清单.md`（已随 `dev_docs` 收敛为本地目录而删除）。结果是这条 MUST「新增 Agent 能力的变更说明 MUST 能定位到 …」在任何一次变更里都无法满足，评审也查不到依据。

## What Changes

- 修改 `agent-harness` 的 Requirement「新增能力对照现行清单」：把引用目标从已删除的 `dev_docs/ARCH_PRD/GUIDE-创建Agent清单.md` 换成真实存在的 `engines/AGENTS.md` 与 `.agents/rules/engines/module-rules/{ae-harness,backend-bridge}.md`，并补一个「引用口径」场景
- 改写该 spec 的 Purpose 一句：对齐目标改为 `engines/AGENTS.md`、两份 module-rules、`engines/ae_harness/agents/README.md`
- 不改任何 Requirements 的**行为**语义：能力仍落 `ae_harness`、角色与流程仍落 `backend_bridge`、仍禁止在 `ae_harness` 新增角色脚本与提示词文件

## 关联文档

无需求编号。本变更是规格文本的事实订正（引用指向失效文档），不引入产品需求；关联的工程口径见 `engines/AGENTS.md` 与 `.agents/rules/engines/module-rules/`。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `agent-harness`: 仅「新增能力对照现行清单」一条 Requirement 的引用目标与场景变化；Purpose 同源订正。其余 5 条 Requirement（创建入口、提示词来源、连接参数、工具挂载、底座边界）不动。

## Impact

| 面 | 影响 |
|---|---|
| 规格 | `openspec/specs/agent-harness/spec.md`：1 条 Requirement 文字 + Purpose 一句 |
| 代码 | 无。`engines/**`、`backend/**`、`frontend/**` 零改动 |
| 门禁 | 无。`python -m run check` 不校验 spec 文本 |
| 流程 | 后续新增 Agent 能力的变更说明改为引用 `engines/AGENTS.md` 与 module-rules，不再引用 `dev_docs` |
