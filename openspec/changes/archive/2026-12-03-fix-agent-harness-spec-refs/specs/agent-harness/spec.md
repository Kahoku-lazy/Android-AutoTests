## MODIFIED Requirements

### Requirement: 新增能力对照现行清单

新增 Agent 能力的变更说明 MUST 能定位到 `engines/AGENTS.md` 的职责与红线，以及 `.agents/rules/engines/module-rules/ae-harness.md` 与 `.agents/rules/engines/module-rules/backend-bridge.md` 的模块规则。能力落在 `ae_harness`，角色与流程落在 `backend_bridge`。变更 MUST NOT 在 `ae_harness` 新增角色脚本或提示词文件。

#### Scenario: 新增一个工具

- **WHEN** 合并一个新增工具的变更
- **THEN** 工具位于 `ae_harness/tools/<域>/`，并登记进目录；角色装配没有回到 `ae_harness`

#### Scenario: 引用目标可达

- **WHEN** 检查一条新增 Agent 能力的变更说明
- **THEN** 它引用的口径文档在仓库里真实存在（`engines/AGENTS.md` 与对应 module-rules 文件），且不再指向 `dev_docs/`
