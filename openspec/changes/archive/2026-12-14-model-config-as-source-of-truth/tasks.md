## 1. 版本内容瘦身

- [x] 1.1 `api._release_payload_for_assistant` 去掉 `model_config_id / model_name / provider / api_key_env / base_url` 五个键，保留 `assistant_id / run_name / system_prompt / agent_kind / tools / skills`；验证：`tests/ai_assistant/api/test_release.py` 断言新版本 payload 里不含这五个键，通过
- [x] 1.2 确认 `publish_assistant` / `publish_workflow` 不因缺模型字段报错；验证：发布链路用例全绿

## 2. 运行时合并实时模型

- [x] 2.1 `api.py` 增加 `_live_model_fields(card)`：读当前配置、校验存在且 `model_kind == "chat"`，异常映射到 `WorkflowRoleMissingError` / `WorkflowBindingError`；验证：灰盒用例覆盖「配置存在 / 指针为空 / 非 chat」三种输入
- [x] 2.2 `resolve_sop_workflow` 与 `resolve_sop_release` 对每一侧合并实时模型字段，返回字典形状不变；验证：`test_workflow_release_binding.py` 新增「改配置后解析结果跟随」断言，8 条用例全绿
- [x] 2.3 `task_list/task_runner.py` 未改动（字典键不变）；验证：`tests/task` 全套通过

## 3. 单聊回归锁定

- [x] 3.1 `test_assistant_threads.py` 新增 `test_send_reads_live_model_config`：已发布助手改配置后，下一轮快照使用新 `base_url`；验证：该用例通过（24 passed）
- [x] 3.2 拒绝路径：无模型指针已由 `test_send_without_model_is_409` 覆盖；删配置被名片 `PROTECT` 外键挡在 ORM 层，`_snapshot_for` 的 LookupError 分支由工作流侧同名用例与发布校验兜底

## 4. 规格与文档

- [x] 4.1 delta 规格两条契约已改写；验证：`openspec validate model-config-as-source-of-truth --strict` 通过
- [x] 4.2 `.agents/rules/backend/module-rules/ai-assistant.md` 补「版本不含模型参数，运行时读当前配置」；验证：只改说明段，无边界条款变化

## 5. 回归与门禁

- [x] 5.1 后端回归：`tests/ai_assistant tests/task` 151 passed
- [x] 5.2 `python -m run check` 34/34 阻塞项通过，含 ruff / vitest / vite-build / vue-tsc / style-gates
- [x] 5.3 人工验收：发布工作流 v1 → 改助手模型服务地址 → 旧任务开跑用的是新地址 → 提示词仍是 v1；改配置不需要重新发布（2026-12-14 实测：release v2 的发布包里仍带着旧 base_url，但把当前配置改成坏地址后 #356 立刻「模型拒绝（502）」、恢复后 #357 通过，两次都钉 release_version=2）
