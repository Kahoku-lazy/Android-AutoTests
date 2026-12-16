## 1. 技能内容

- [x] 1.1 新增 `engines/backend_bridge/skills/platform/govee-home/SKILL.md`，按真机复核写明快照浮层箭头、模式蓝色填充与底部面板切换、DIY 保存后回列表完成条件；验证：`python -m pytest -c tests/pytest.ini tests/ai_assistant/integration/test_skill_pack_assembly.py -q` 中技能注册表可读出 `govee-home`。

## 2. 工作流解析与绑定传技能

- [x] 2.1 在 `backend/apps/ai_assistant/services/sop_workflows.py` 的 `_resolve_side` 返回实时名片 `skills`；验证：`test_workflow_release_binding.py` 的实时回落断言通过。
- [x] 2.2 在 `backend/apps/task_list/task_runner.py` 的 `_binding` 把 `skills` 与任务创建者的管理员资格写入 `RoleBinding`，并让 SOP/goal/team 三处调用都传入；验证：`python -m pytest -c tests/pytest.ini tests/ai_assistant/api/test_workflow_release_binding.py -q`。
- [x] 2.3 在 `engines/backend_bridge/workflow/bound_roles.py` 为 `RoleBinding` 增加带默认值的 `skills` / `include_admin_skills`，在 `build_bound_agent` 中把已注册技能目录传给 `create_agent(skills_or_loaders=...)`，不挂载技能声明工具；验证：集成测试断言技能进入工具包且 role tools 不变。

## 3. 测试与门禁

- [x] 3.1 扩充 `tests/ai_assistant/api/test_workflow_release_binding.py`：发布版本带技能并在解析与 `_binding` 中保留；实时回落带技能；旧版本无 skills 视为空。运行 `python -m pytest -c tests/pytest.ini tests/ai_assistant/api/test_workflow_release_binding.py -q`。
- [x] 3.2 扩充 `tests/ai_assistant/integration/test_skill_pack_assembly.py`：`govee-home` 技能可解析、声明 adb 工具域；`build_bound_agent` 传入技能后工具包提示含技能名并有 `Skill` 查看器；无技能时不注册技能查看器。运行 `python -m pytest -c tests/pytest.ini tests/ai_assistant/integration/test_skill_pack_assembly.py -q`。
- [x] 3.3 运行 `python -m ruff check` 改动文件、engines 两个检查脚本（`python -m scripts.check_engines_agents_style --path engines/backend_bridge`、`python -m scripts.docstrings check --path engines/backend_bridge`）与 `python manage.py check`；结果如实记录。
