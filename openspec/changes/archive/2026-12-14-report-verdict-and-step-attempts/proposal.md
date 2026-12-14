## Why

报告结论与任务结论目前是两套互不相干的判据：任务看 SOP 每一步的验收结论，报告只看「工具调用有没有报错」。2026-12-11 取证（`temps/report-verdict-retry-forensics.md`）显示：本机 2 条失败 SOP 任务的报告 **100% 判「通过」**；SOP 默认的 3 次重试在报告里完全看不到；一旦发生重试，子目标分组标签整体后移一位，重试被记成后续步骤，甚至出现 SOP 里根本不存在的组名。报告是交付物，结论错了等于交付物错了。

## What Changes

- **报告结论与任务结论同源**：`meta.ok` 改由每一步的验收结论派生（有步骤段时），`运行中断` 仍最高优先；目标编排取验收者的结构化结论（`pass` / `fail` / `impossible`）、团队编排取模块清单校验结论；无步骤段的单角色文档保留既有工具异常口径。
- **文档补齐步骤口径字段**：`checks[]` 增 `passed` / `attempts` / `message` / `state`；`phases[]` 增 `attempt` / `passed` / `state`；`steps[]` 增 `sop_step` / `sop_attempt`。
- **步骤归属改取运行期步骤事件**（按步骤名 + `attempt`），**BREAKING**（内部口径）：不再按回复出现顺序计数分配步骤号，不再从回复正文的 `### 目标：` 推断步骤边界。
- **重试可见**：子目标标题行显示「第 N 次尝试」与「通过 / 未通过 / 未执行」；概览「验收事项」同步显示尝试次数与结论。
- **未执行与失败分开**：SOP 因某步驳回用尽而提前结束时，之后从未开始的步骤标「未执行」，不计入未通过数。
- **KPI「失败」改为未通过步骤数**（文档无步骤段时仍为工具失败数），消除失败任务显示「失败 0」的矛盾。
- **报告台账新增「结论」列**：SOP 行显示 `PASS` / `FAIL` 短标记，智能体行显示「—」；据此改写既有「台账六列、不含结果摘要」的要求。
- **`ae-harness-sop-report` 与现行查看器对齐**：五页签与「阶段」页签条款退役，「步骤卡带尝试次数与验证结论」的口径改由报告查看器的子目标分组行承载。
- **历史报告可重建**：复用既有的「对齐记录 MUST 能单文件重渲染同一份报告」要求，提供一次性重建脚本（默认 dry-run + 备份），不新增能力。

## 关联文档

无 PRD 编号：需求来自 2026-12-11 的线上取证与用户复核。

- 取证报告：`temps/report-verdict-retry-forensics.md`
- 决策记录：结论口径、未执行语义、重试文案、台账加列四项已于 2026-12-11 与需求方逐项确认

## Capabilities

### New Capabilities

（无）：结论同源、字段补齐、历史重建都属于既有能力内的行为修正。

### Modified Capabilities

- `report-document-viewer`: 结论判据（SOP / 目标 / 团队 / 单角色四路）、文档步骤口径字段、子目标标题行与验收事项的尝试与结论、KPI「失败」语义、旧报告缺字段的降级、步骤归属来源。
- `ae-harness-sop-report`: 五页签与「阶段」页签条款退役；「尝试次数与该步验证结论」改由子目标分组行承载；步骤边界 MUST 取自运行期步骤事件（强化，禁止文本推断）。
- `report-ai-task-list`: 台账新增「结论」列，改写「列集合不含结果摘要、行内不渲染通过/失败标识」的既有要求。

## Impact

| 面 | 影响 |
| --- | --- |
| 引擎 | `engines/ae_harness/event/{aligned,record,report_model}.py`、`engines/ae_harness/workflow/{goal,team,sop/runner}.py`、`engines/backend_bridge/workflow/{bound_sop,bound_team}.py` |
| 后端 | `backend/apps/report_generator/report_inventory.py`（行增 `verdict`）、`report_documents.py`（`meta` 透传新字段）；`task_runner.py` 的目标/团队收尾改用运行结果里的结论，不再自行判定 |
| 前端 | `modules/report-generator/{types.ts,constants.ts,index.vue,index.style.css}`、`viewer/{index.vue,ReportTree.vue,OverviewPanel.vue}` |
| 规格 | 三个 capability 的 delta；归档顺序受未归档变更 `report-document-rendering` 影响（同一 capability），需先合并或先归档 |
| 测试 | `tests/arch/unit/{test_aligned_report_contract,test_sop_report_contract}.py`（前者现有 2 条存量红测需一并修）、`tests/report/integration/**`、`frontend/tests/report-generator/p0/**` |
| 数据 | `logs/agents/backend_bridge/**/*.report.json` 历史重建（脚本默认 dry-run，先备份） |
| 兼容 | 新字段全部可选；旧报告缺字段时查看器降级为当前呈现，MUST NOT 报错 |
