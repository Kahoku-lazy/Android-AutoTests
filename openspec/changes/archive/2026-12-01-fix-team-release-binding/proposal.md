## Why

团队编排（team / 需求拆解）的工作流一旦发布，任务开跑必然以「平台错误：`'members'`」失败。发布版本只冻结了执行/验收两侧，队长与成员绑定被丢掉，而 team 任务开跑又按发布版本解析，取 `members` 时直接抛 `KeyError`。2026-12-01 的任务 299 就是这样在 0.2 秒内失败的；且「退回草稿」也不会恢复，因为解析只看是否存在发布版本。

## What Changes

- 工作流发布按编排分支冻结运行内容：team 编排的版本写入队长与成员（含每名成员的说明），不再写成 SOP 形状的空 `executor` / `verifier`。
- 解析工作流绑定按编排返回对应形状：team 返回 `leader` + `members`，sop / goal 继续返回 `executor` + `verifier`。
- 解析时若发布版本缺少该编排必需的绑定（历史遗留的坏版本），回落到工作流实时配置，MUST NOT 再把任务打成平台错误。
- 已有发布版本的 team 工作流无需清洗数据即可重跑；作者下一次重新发布时会生成形状正确的版本。

## 关联文档

无关联 PRD。这是一次缺陷修复：修复 2026-12-01 任务 299（需求分析）0 秒失败，根因是 team 编排的发布版本丢字段。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `assistant-release`: 发布冻结的内容与解析形状按编排区分；team 版本必须含队长与成员；版本缺绑定时的回落规则。

## Impact

- 代码：`backend/apps/ai_assistant/api.py`（`publish_workflow`、`resolve_sop_workflow`、`_resolved_from_release`）。
- 数据：不改表结构；已存在的 team 发布版本通过回落规则继续可用，新发布版本形状正确。
- 下游：`backend/apps/task_list/task_runner.py` 的 team 开跑路径不再触发 `KeyError`；SOP 版本锁定与 goal 编排解析行为不变。
- 测试：`tests/ai_assistant/api/test_workflow_release_binding.py` 增加 team 发布/解析与历史坏版本回落两条灰盒用例。
