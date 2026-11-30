## 1. 后端

- [x] 1.1 `SopWorkflowInputSerializer` 加 `revision`（可选整数），`SopWorkflowDetailView.patch` 透传
- [x] 1.2 `api.update_sop_workflow` 增加 `revision: int | None`，写字段前比对；不一致抛冲突并保持字段不变
- [x] 1.3 视图把冲突映射成 409「内容已变化，请先刷新」

## 2. 前端

- [x] 2.1 `api/assistants.ts#updateSopWorkflow` 支持 `revision`
- [x] 2.2 `SopWorkflowEditor.save` 带上 `props.workflow.revision`
- [x] 2.3 保存失败展示 409 文案，不覆盖本地表单

## 3. 测试与文档

- [x] 3.1 新增「并发保存被拦」「带新版本号可保存」「不带版本号仍可保存」三条灰盒断言（合并为一条功能用例 + 两个场景）
- [x] 3.2 模块文档补「工作流的乐观锁」一句
- [x] 3.3 `python -m run check` + `vue-tsc --noEmit` + `openspec validate --strict`
