## 目标

把名片上已经验证过的 `revision` 语义平移到工作流，不引入第二套冲突口径。

## 设计

- **入参**：`SopWorkflowInputSerializer` 增加 `revision = IntegerField(required=False)`；`SopWorkflowDetailView.patch` 把它透传给 `api.update_sop_workflow(workflow, ..., revision=...)`。
- **校验时机**：`update_sop_workflow` 在 `prepare_workflow` 之后、写字段之前比对。比对照失败 MUST NOT 改动任何字段（避免半写）。
- **异常**：复用 `AssistantRevisionConflict`（已存在于 `assistant_cards.py`，仅名片用）。若跨模块复用不便，改抛 `ValueError` 并在视图映射 409；**不新增异常类**。
- **返回**：`SopWorkflowOutputSerializer` 已含 `revision`，前端保存成功后用响应刷新卡片本地值。
- **前端**：`SopWorkflow` 类型已有 `revision?`；`SopWorkflowEditor.save` 把 `props.workflow.revision` 放进 PATCH 体；`SopWorkflowSection` 保存成功后整列重拉（现有行为）即可刷新版本号。

## 备选与否决

- 用 `updated_at` 做冲突判定：时间戳精度与并发窗口不可靠，否决。
- 给工作流单独造一套 ETag/If-Match：与名片的 `revision` 形成两套口径，否决。

## 风险与回退

| 风险 | 影响 | 回退 |
|---|---|---|
| 前端多标签页持有旧版本号 → 409 | 预期行为，提示刷新 | 去掉前端回传即可退回无条件保存 |
| 脚本调用不带 revision | 不受影响（按兼容语义放行） | — |

## 验证

- 灰盒：`tests/ai_assistant/api/test_sop_workflows.py` 增「A 先存、B 用旧版本号 → 409 且字段未变」「带新版本号 → 200 且 revision+1」。
- 门禁：`python -m run check`；前端 `vue-tsc --noEmit`。
