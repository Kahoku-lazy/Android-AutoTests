## 1. 契约守护与基线

- [x] 1.1 修 `tests/arch/unit/test_aligned_report_contract.py` 的 2 条存量红测：`_write_events(` 断言改到 `raw.py` 的实际落点；`test_renderers_are_gone` 从「文件必须不存在」改为「报告链路不得调用渲染器」（断言 `run_goal` / `run_team` 里不再出现 `HtmlReportRenderer().save(`，并断言新报告不产出 `*.html`）。验证：`.\.venv\Scripts\python.exe -m pytest -c tests/pytest.ini tests/arch/unit -q` 全绿（改前 2 failed，改后 0 failed 且不新增 skip）
- [x] 1.2 在 `tests/report/integration/` 新增 `test_report_verdict.py`：构造 4 份对齐记录夹具（全通过 / 中间步重试后通过 / 中间步驳回用尽 / 中止），断言生成文档的 `meta.ok`、`checks[].state`、`phases` 个数与步骤数，以及无步骤段文档仍按工具异常判 PASS。验证：`.\.venv\Scripts\python.exe -m pytest -c tests/pytest.ini tests/report -q` 全绿

## 2. 引擎：步骤口径字段与分组归属

- [x] 2.1 在 `engines/ae_harness/event/report_model.py` 新增 `resolve_step_of(document)`：按 `events[]` 的 `SOP_STEP_STARTED`（步骤名 + `attempt`）把带 `reply_id` 的事件绑定到步骤；兜底顺序为事件流 → `steps[].reply_ids` → 归入首组。验证：对 4 份真实样本调用，输出的分组标签逐条等于 SOP 步骤名，且不再出现「把灵敏度调到 30% 以下」这类正文组名
- [x] 2.2 `_aligned_phases()` 改用 `resolve_step_of()`，删除 `_PHASE_RE` / `_phase_of()` 文本兜底；同一步骤的多次尝试归入同一分组并按 `attempt` 升序。验证：`20261211_162434` 出 4 组、`20261211_161435` 出 5 组、`20261211_161927` 出 5 组、`20261211_162150` 出 6 组（脚本 `temps/verify_report_chain.py`）
- [x] 2.3 `_check()` 扩为 `subject` / `description` / `passed` / `attempts` / `message` / `state`，`state` 按「`attempts==0` → `unrun`、`passed` → `passed`、否则 `failed`」派生；`_aligned_steps()` 与 `_run_step()` 补写出 `sop_step` / `sop_attempt`。验证：`test_report_verdict.py` 断言四个字段齐全，未知字段不多出
- [x] 2.4 `phases[]` 写入 `attempt` / `passed` / `state`；没有步骤段的文档不得写出上述任何字段；未开始的步骤仍出分组且 `count` 为 0、无空角色块。验证：同一用例断言单角色文档不含这些键，SOP 文档含
- [x] 2.5 engines 自检。验证：`.\.venv\Scripts\python.exe -m utils.check_gates --only engines-agents-style`；在 `.agents\skills\engines-docstring-check` 下 `python -m scripts.docstrings check` 无本次新增问题

## 3. 引擎：结论判据与注入通道

- [x] 3.1 新增 `resolve_verdict(document, injected=None)`（优先级：`运行中断` > 步骤段 > 注入结论 > 工具异常），`_aligned_meta()` 与 `build_run_report()` 统一走它；`meta.verdict` 文案为「通过 / 未通过 N 步：步骤名… / 运行中断：原因 / 目标结论 impossible」。验证：`test_report_verdict.py` 四条路径各一例；真实样本 `162434`、`161435` 的 `meta.ok` 变为 `false`
- [x] 3.2 `build_run_report()` / `write_run_document()` 增可选 `verdict` 参数；`run_goal()` 把流式捕获到的结构化结论（`pass` / `fail` / `impossible` + message）转成注入结论传给 `write_run_document()`。验证：构造 `RunRecord` 覆盖「工具全成功但结论 impossible」时 `meta.ok=false`、`meta.verdict` 含 `impossible`
- [x] 3.3 `run_team()` 增可选 `verdict_of: Callable[[str], dict]`，写报告前用队长回复算出结论；`engines/backend_bridge/workflow/bound_team.py` 注入 `run_team_breakdown`。未注入时行为与今天一致。验证：`run_team_breakdown` 返回 `passed=false` 时 `meta.ok=false`；不传回调时 `meta.ok` 仍按工具异常
- [x] 3.4 `run_goal()` / `run_team()` 去掉 `HtmlReportRenderer().save(record)` 调用（保留类与手工入口），使目标/团队链路不再产出 `*.html`。验证：跑一条目标编排任务后运行目录只有 `*.report.json`；`tests/arch/unit/test_aligned_report_contract.py` 的渲染器断言通过
- [x] 3.5 依赖方向复核。验证：`.\.venv\Scripts\python.exe -m utils.gen_arch_stats --check-boundaries` 通过（`engines/` 仍无 `apps.*` / `django.*` import）

## 4. 前端：报告页

- [x] 4.1 `frontend/src/modules/report-generator/types.ts`：`ReportCheck` 增 `passed` / `attempts` / `message` / `state`（可选），`ReportPhase` 增 `attempt` / `passed` / `state`，`ReportStep` 增 `sop_step` / `sop_attempt`。验证：`cd frontend; npm run typecheck` 通过
- [x] 4.2 `viewer/ReportTree.vue` 子目标标题行追加结论与尝试次数：单次「通过 / 未通过」、多次「第 N 次尝试通过 / 未通过」、未开始「未执行」；缺字段时退回现有「耗时 · 次数 · 角色」。验证：`npx vitest run tests/report-generator` 断言三种文案与降级文案
- [x] 4.3 `viewer/OverviewPanel.vue` 验收事项逐条给出结论与尝试次数，未执行条目不给通过标记。验证：同一 vitest 用例断言「第 3 次尝试通过」「未执行」
- [x] 4.4 `viewer/index.vue`「失败」卡改为 `checks` 里 `state === "failed"` 的条数，无 `checks` 时回落 `summary.failed`；结论卡备注保留后端原文。验证：vitest 断言「1 步未通过 + 2 步未执行」显示 `1`，无步骤段文档显示工具失败数
- [x] 4.5 旧文档降级：`checks` 无 `state` / `attempts`、`phases` 无 `attempt` 时页面不报错、不显示空括号与占位符。验证：vitest 用旧结构夹具断言标题行与今天一致

## 5. 后端与前端：台账结论列

- [x] 5.1 `backend/apps/report_generator/report_inventory.py` 的 `_sop_item()` 增 `verdict`：`payload.status == "success"` → `pass`，否则 `fail`；智能体行不给该字段（不扫磁盘、不加 IO）。验证：新增断言于 `tests/report/integration/` 下现有台账用例，断言 SOP 行有 `verdict`、agent 行无
- [x] 5.2 `frontend/src/modules/report-generator/constants.ts` 列表列改为「来源、结论、AI助手、用例、关联、生成时间、操作」；`index.vue` 增结论单元格（PASS / FAIL 语义色 + 文字，智能体行「—」）。验证：`npx vitest run tests/report-generator` 断言表头顺序与两种行的取值
- [x] 5.3 重生成接口基线。验证：`.\.venv\Scripts\python.exe manage.py spectacular --file openspec/openapi.yaml --validate` 后 `.\.venv\Scripts\python.exe -m utils.check_openapi_coverage` 通过

## 6. 历史报告重建

- [x] 6.1 新增 `utils/rebuild_reports.py`：`--run <run>` / `--all` / `--apply`；默认干跑输出「分组数、结论、字段差异」，`--apply` 才写盘并先把原件备份到 `temps/report-backup/<run>/`；缺 `aligned.json` 或 `source != aligned` 的跳过并计数。验证：`python -m utils.rebuild_reports --run 20261211_162434` 干跑输出结论由「通过」变「FAIL」且分组数 4，不写盘
- [x] 6.2 用 4 份样本干跑做回归：`162434` 4 组、`161435` 5 组、`161927` 5 组、`162150` 6 组，且 `162434` / `161435` 结论为 FAIL；随后 `--apply` 一份样本并人工核对页面。验证：干跑输出与 `temps/report-verdict-retry-forensics.md` 的样本表一致

## 7. 门禁与真机验收

- [x] 7.1 全量门禁。验证：`.\.venv\Scripts\python.exe -m run check` 通过；`.\.venv\Scripts\python.exe -m pytest -c tests/pytest.ini -m "unit or integration"` 通过；`cd frontend; npm test && npm run lint:styles` 通过
- [x] 7.2 真机跑一条 4 步 SOP 任务，其中一步验收驳回 1 次后通过：报告结论 PASS、该步显示「第 2 次尝试通过」、分组数等于步骤数、任务清单与报告结论一致。验证：人工核对页面 + 报告 `*.report.json`
- [x] 7.3 真机跑一条会失败的 SOP 任务（某步用尽 3 次）：任务清单 ❌ 与报告 FAIL 同时成立，报告该步显示「第 3 次尝试未通过」、后续步骤显示「未执行」、「失败」卡为未通过步骤数。验证：人工核对页面与 `*.report.json`
- [x] 7.4 旧报告回归：打开一份重建前的旧报告，页面正常降级（不显示尝试次数、不报错）。验证：人工核对
- [x] 7.5 归档前收尾：确认未归档变更 `report-document-rendering` 不再写入「五页签」版 delta（否则两次归档互相覆盖）；它同时含 `报告工作台单路由约束` 的 REMOVED 与 `报告工作台两路由约束` 的 ADDED，而主规格已改为两路由，归档前须删掉这对 delta；同步 `openspec/specs/ae-harness-sop-report/spec.md` 的 Purpose（现文仍写「五页签报告、按步骤切分的阶段视图」）；按需同步 `.agents/docs/glossary/engines.md`。验证：`npx --no-install openspec validate report-verdict-and-step-attempts` 通过 + 人工复核 Purpose 与 delta 一致

## 8. 分组内按尝试分块

- [x] 8.1 引擎：`phases[].blocks[]` 增 `attempt`，`_blocks()` 按「尝试序号 → 角色 → agent」切块；无步骤段的按轮分组不写该字段。验证：重建 `20261211_215253` 后首组 blocks 的 attempt 依次为 `1,1,2,2,3,3`，未执行分组 blocks 为空
- [x] 8.2 前端：`ReportBlock` 增 `attempt`；`ReportTree.vue` 分组内先按 attempt 分组、次数 > 1 时渲染「第 N 次」块头再渲染角色块，单次尝试不渲染该层；`index.style.css` 补块头样式。验证：`npx vitest run tests/report-generator` 断言两次尝试出现「第 1 次/第 2 次」、单次尝试无块头
- [x] 8.3 测试：`test_report_verdict.py` 断言 blocks 带 attempt 且按次切块（通过例 `[1,1,2,2]`、驳回例 `[1,1,2,2,3,3]`）、无步骤段不带该字段。验证：`pytest -c tests/pytest.ini tests/report/integration/test_report_verdict.py` 全绿
- [x] 8.4 重建真机报告并核对页面：`20261211_215253` 首组展开后依次出现「第 1 次/第 2 次/第 3 次」，每块下执行者+验收者共 6 行。验证：`python -m utils.rebuild_reports --run 20261211_215253 --apply` + 页面截图（`temps/report-attempts.png`）

## 9. 概览验收事项着色

- [x] 9.1 `viewer/OverviewPanel.vue` 验收事项的结论按状态着色：通过用 `--app-status-success-text`、未通过用 `--app-status-danger-text`、未执行保持次级色；`rv-check__state` 带 `is-passed` / `is-failed` / `is-unrun`。验证：`npx vitest run tests/report-generator` 断言三类 class；页面计算色为 `rgb(45,122,49)` 与 `rgb(178,56,56)`


