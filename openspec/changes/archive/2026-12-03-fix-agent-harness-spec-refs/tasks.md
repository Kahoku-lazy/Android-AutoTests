## 1. 规格订正

- [x] 1.1 归档前改写 `openspec/specs/agent-harness/spec.md` 的 Purpose 一句为：对齐目标改为 `engines/AGENTS.md`、两份 module-rules、`engines/ae_harness/agents/README.md`；验证：`git grep -n "dev_docs" openspec/specs/agent-harness/spec.md` 无命中
- [x] 1.2 应用 delta：Requirement「新增能力对照现行清单」按 delta 全文替换主 spec 中的同条；验证：`openspec show agent-harness --type spec` 该条内不再出现 `GUIDE-创建Agent清单`，且含「引用目标可达」场景

## 2. 一致性收尾

- [x] 2.1 复核 spec 内所有被引用的路径都存在：`engines/AGENTS.md`、`.agents/rules/engines/module-rules/ae-harness.md`、`.agents/rules/engines/module-rules/backend-bridge.md`、`engines/ae_harness/agents/README.md`；验证：逐个 `Test-Path` 为 True
- [x] 2.2 全库扫一遍其它活规格的失效引用：`git grep -n "dev_docs" -- openspec/specs`；验证：命中仅为历史变更单（`openspec/changes/archive/**`）或确认后逐条订正
- [x] 2.3 归档本变更：`openspec archive fix-agent-harness-spec-refs --yes`；验证：`openspec validate agent-harness` 通过，`openspec list --json` 不再列出该变更
