## 1. 发布侧按编排冻结

- [x] 1.1 `publish_workflow` 增加 team 分支：写 `leader` 与 `members`（每名成员含 `description`），验证 `tests/ai_assistant/api/test_workflow_release_binding.py` 新增的 team 发布用例通过
  **验证结果**：`test_team_release_freezes_leader_and_members` 通过；payload 含 `leader`、`members`，成员带 `description`，不含 `executor`。
- [x] 1.2 保持 sop / goal 的 `executor` / `verifier` payload 不变，验证 `test_published_workflow_task_resolves_run_binding` 与 `test_same_display_name_keeps_snapshot_and_live_names_aligned` 仍通过
  **验证结果**：两条用例通过；`test_ai_assistant_api` 全套 74 条通过。

## 2. 解析侧按编排取形状

- [x] 2.1 `_resolved_from_release` 按 payload 的 `orchestration` 返回 team 或两侧形状，并刷新 team 运行名；验证 team 解析用例拿到 `leader` + `members`
  **验证结果**：`resolve_sop_workflow(workflow.id)` 返回 `leader`/`members`；改名后解析用新显示名，版本留痕不变。
- [x] 2.2 `resolve_sop_workflow` 在发布版本缺该编排必需绑定时回落实时配置；验证历史坏版本用例开跑不漏 `members`
  **验证结果**：`test_legacy_team_release_falls_back_to_live_binding` 通过；回落不改写发布版本 payload。

## 3. 回归与门禁

- [x] 3.1 运行 `python -m pytest -c tests/pytest.ini tests/ai_assistant/api/test_workflow_release_binding.py tests/ai_assistant/api/test_sop_workflows.py`
  **验证结果**：15 通过；另跑 `tests/ai_assistant/api` 74 通过、`tests/task` 39 通过。
- [x] 3.2 运行 `python manage.py check` 与 `ruff check backend/apps/ai_assistant`、`ruff format --check`，确认无告警
  **验证结果**：check 0 issues；ruff 全部通过，21 个文件格式合规。
- [x] 3.3 用现有库核对工作流 13：`resolve_sop_workflow(13)` 返回 `leader` + `members`，任务 299 可重跑
  **验证结果**：leader `20261201_3QK`、成员 `20261125_EZO`（拆解固件相关用例测试点）与 `20261201_1WR`（拆解软件 APP相关测试带你）；工作流 12 仍返回 `executor`/`verifier` + version。
