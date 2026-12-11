## 1. 引擎：子目标耗时与工具卡耗时

- [x] 1.1 新增 `engines/ae_harness/event/phase_time.py::annotate(phases, steps, spans)`：从 `phases[].blocks[].items[].step` 建 step→子目标索引，工具 span 按 `step`、模型 span 按同 `round` 内首个工具 span 的 `step` 累加 `model_ms` / `tool_ms`；`steps[].span_ms` 为 0 时用对应工具 span 回填。验证：对 `logs/agents/backend_bridge/20261211_161435/20261211_161435_sop_bound.report.json` 直接调用，六个子目标都得到两个字段且 `Σ(model_ms + tool_ms) ≤ cost_s`（实测应约 285s ≤ 289.56s）
- [x] 1.2 `build_aligned_report()` 与 `build_run_report()` 各接入一行；`spans` 为空时不写出 `model_ms` / `tool_ms`。验证：`python -m pytest -c tests/pytest.ini tests/arch/unit/test_aligned_report_contract.py` 通过；空 spans 文档断言不含这两个键
- [x] 1.3 engines 自检。验证：在 `.agents/skills/engines-agents-style-check` 下 `python -m scripts.check_engines_agents_style` 0 findings；在 `.agents/skills/engines-docstring-check` 下 `python -m scripts.docstrings check` 对 `engines/ae_harness/event/phase_time.py` 无非豁免问题

## 2. 前端共享助手

- [x] 2.1 新增 `frontend/src/shared/helpers/units.ts`：迁入 `ValueParts` / `tokenParts`（阈值不变），新增 `formatToken(value)`（`K` 一位小数、`M`/`B` 两位，`< 1000` 原值）；删除 `modules/dashboard/helpers/valueParts.ts`，改 `dashboard/index.vue` 与 `dashboard/helpers/modelLineTooltip.ts` 的 import，把 `frontend/tests/dashboard/p0/token-parts.spec.ts` 迁为 `frontend/tests/shared/p0/units.spec.ts`。验证：`cd frontend; npm run typecheck` 通过，`npx vitest run tests/shared tests/dashboard` 全绿
- [x] 2.2 新增 `frontend/src/shared/helpers/duration.ts::formatDuration(ms)`：`< 60s → 45s`、`< 3600s → 5min19s`、否则 `1h30min20s`，负值 / 非有限值返回空串。验证：新增 `frontend/tests/shared/p0/duration.spec.ts` 覆盖 0 / 45s / 5min19s / 1h30min20s / 负值 / NaN 并全绿

## 3. 报告查看页

- [x] 3.1 `modules/report-generator/types.ts`：`ReportPhase` 增可选 `model_ms` / `tool_ms`。验证：`npm run typecheck` 通过
- [x] 3.2 `viewer/ReportTree.vue` 子目标标题行追加「模型时间 X · 工具时间 Y」，缺失时退回「N 次调用 · M 个角色」。验证：`frontend/tests/report-generator/p0/report-viewer.spec.ts` 断言新文案与降级文案
- [x] 3.3 `viewer/StepCard.vue` 工具卡耗时改读回填后的 `span_ms`，为空时不渲染该段。验证：同一用例断言工具卡出现 `ms` 文本
- [x] 3.4 `viewer/index.style.css` 把 KPI 卡片标签字号提到 20px（`.report-workbench .kpi-row .kpi-card--kpi .kpi-card__label`）。验证：`cd frontend; npm run lint:styles` 通过 + 浏览器实测标签 computed `font-size` 为 20px
- [x] 3.5 `viewer/index.vue` 结论卡改 `PASS` / `FAIL` 并在默认插槽显示 `meta.verdict` 原文；第六张卡标签改「词元」、数值改 `formatToken`。验证：`report-viewer.spec.ts` 断言 `PASS`、`词元`、`3.05M` 与原文备注
- [x] 3.6 `viewer/index.vue` 页签重排为「概览 / 截图 / 报告」、`view` 默认 `overview`、底部调用数改以 `meta.summary.tool_calls` 兜底；同时删除 trace 面板及其 `tracePart` / `ensureTrace` / `timeline` / `openCalls` / `toggleCall` / `stepMap` / `AppTooltip` 依赖。验证：`report-viewer.spec.ts` 断言页签顺序、首屏默认面板、底部调用数非 0；`npx vue-tsc --noEmit` 无未使用变量报错
- [x] 3.7 `viewer/OverviewPanel.vue`：结论行改 `PASS` / `FAIL` + 原文，「Token」行改「词元」并按 `formatToken` 显示输入 / 输出 / 缓存。验证：同一用例断言概览三档数值

## 4. 门禁与真机验收

- [x] 4.1 前端门禁。验证：`cd frontend; npm run typecheck && npx vitest run tests/report-generator tests/shared tests/dashboard && npm run lint:styles` 全绿
- [x] 4.2 真机复核：启动平台后打开一份新跑完的报告。验证：①子目标行有模型/工具耗时且量级合理 ②工具卡显示单次耗时 ③旧报告只显示次数与角色数、不报错 ④标签 20px ⑤结论 `PASS`/`FAIL` + 原文 ⑥首屏概览、页签顺序正确 ⑦底部调用数非 0 ⑧词元显示 `3.05M` 类
