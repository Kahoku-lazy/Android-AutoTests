## Why

模型参数和提示词被一起冻结在发布版本里，但两者的运维节奏完全不同：提示词要「测过再发」，模型端点（`base_url`、`model_name`、密钥变量）要「出事立刻切」。现在改一次端点，得把所有已发布工作流逐个重新发布才能生效；而助手单聊又是实时读配置——同一份配置在两条链路上有两套语义。

## What Changes

- **BREAKING**（行为）：发布版本不再包含模型标识、模型名、厂商、服务地址；模型参数一律在运行时读当前配置。
- 助手对话、SOP 任务、goal / team 任务装配模型时，全部读取 `ai_model_configs` 的当前行；任务记下的版本号只用于回放**编排内容**（提示词、工具、成员、编排、种类、显示名）。
- 发布前仍校验「助手已绑定 chat 类模型且配置存在」；配置被删/被停用时，运行期拒绝并给出明确错误。
- 改写 `assistant-release` 的两条契约：「发布冻结当前运行内容」「使用方读取冻结版本」。
- 本单改写自 `freeze-model-config-on-publish`（原名与最终结论相反，已重命名）。

## 关联文档

无关联 PRD。依据：`temps/platform-model-config-plan.md`（决策 D1 配置即真相）与 `temps/model-config-architecture.html`；行为基线是 `openspec/specs/assistant-release/spec.md`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `assistant-release`: 版本内容去掉模型四件套；使用方在运行时读当前配置，版本号只回放编排内容。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码 | `backend/apps/ai_assistant/api.py`（payload 构造、`resolve_sop_workflow` / `resolve_sop_release` 合并实时模型字段）；`services/assistant_threads.py` 保持实时读，补断言 |
| API | 无新增字段；发布响应里的版本内容不再含模型字段 |
| DB | 无迁移；旧发布记录里的模型字段保留但**不再被读取**，回滚安全 |
| 测试 | `tests/ai_assistant/api/{test_release,test_workflow_release_binding,test_sop_workflows}.py`；新增「改配置后旧任务生效」「版本不含模型字段」用例 |
| 文档 | `.agents/rules/backend/module-rules/ai-assistant.md` 补「版本不含模型参数」口径 |
