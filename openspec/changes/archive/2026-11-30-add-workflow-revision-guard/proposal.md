## Why

`assistant-release` 的「同时编辑不得互相覆盖」在名片上已经生效（`update_assistant` 比对 `revision`），工作流侧只做了一半：后端 `update_sop_workflow` 完全不看版本号，前端编辑工作流也不持有版本号。结果是两个作者先后保存同一条工作流时，后保存的人静默覆盖前一个人的改动——而这正是本轮刚补上的「工作流编辑会回草稿」最容易踩的时刻（回草稿后两个人都会以为自己在改同一条草稿）。

## What Changes

- 工作流列表接口已返回 `revision`；前端工作流卡片/编辑弹窗持有它，保存时随 `PATCH /api/ai/sop-workflows/{id}/` 回传。
- `update_sop_workflow` 比对入参 `revision` 与库中值：不一致抛 `AssistantRevisionConflict`（复用既有异常），视图映射 409「内容已变化，请先刷新」。
- 不回传 `revision` 的请求保持现在的无条件保存语义（兼容脚本与单作者场景），MUST NOT 因为缺字段而报错。
- 保存成功后把新 `revision` 写回前端卡片，避免连改两次误报冲突。

**不新增**：数据库迁移（`revision` 列已存在）、新异常类、新端点、依赖方向变化。

## Capabilities

### Modified Capabilities

- `assistant-release`：乐观锁的客户端义务从「名片」扩展到「工作流」，并写明缺失版本号时的兼容语义。

### New Capabilities

（无）

## Impact

- **代码**：`backend/apps/ai_assistant/api.py`、`views_drf.py`（409 映射）、`frontend/src/modules/ai-assistant/{types.ts,api/assistants.ts,components/SopWorkflowEditor.vue,SopWorkflowSection.vue}`
- **测试**：`tests/ai_assistant/api/test_sop_workflows.py`（新增冲突用例）
- **文档**：`.agents/docs/apps/ai_assistant/ai_assistant_agent_config_and_cards.md`
- **契约**：`PATCH /api/ai/sop-workflows/{id}/` 新增可选入参 `revision`，新增 409 分支
