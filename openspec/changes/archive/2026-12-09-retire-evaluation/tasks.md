## 1. 留档与迁移

- [x] 1.1 导出 7 张表到 `temps/eval_tables_backup_2026-12-09.json`（列名 + 行数据），验证：文件行数与 `select count(*)` 一致
- [x] 1.2 生成删除 5 个 `AssistantEval*` 模型的迁移，验证：`makemigrations --check` 无新增差异
- [x] 1.3 生成删除 `KsEvalRun` / `KsEvalQuery` 的迁移，验证：同上
- [x] 1.4 执行两个迁移，验证：`show tables like 'ai_eval_%'` 与 `'ks_eval_%'` 均为空

## 2. 后端·助手评测

- [x] 2.1 删 `services/eval_scores.py`、`services/eval_suite.py`
- [x] 2.2 删 `models.py` 5 个 `AssistantEval*` 模型
- [x] 2.3 清 `api.py` 的 14 个函数、`__all__` 3 项与相关 import
- [x] 2.4 清 `views_drf.py` 7 个视图类与 `urls.py` 8 条路径、8 个 import
- [x] 2.5 清 `backend/shared/api_docs.py` 7 条评测资源标签
- [x] 2.6 删 `tests/ai_assistant/api/test_eval_run.py`、`test_eval_cases.py`，清 `test_release.py` 中评分相关用例
- [x] 2.7 验证：`python -m pytest -c tests/pytest.ini tests/ai_assistant -q` 全绿

## 3. 后端·知识库评测

- [x] 3.1 删 `eval_corpus.py`、`eval_generation.py`、`eval_metrics.py`、`eval_runner.py`
- [x] 3.2 删 `KsEvalRun`、`KsEvalQuery` 模型与其 `api.py` 函数
- [x] 3.3 清 `urls.py` 两条 `evaluations/` 路径与对应视图
- [x] 3.4 删 `tests/knowledge_search/test_eval_api.py`、`test_eval_runner.py`
- [x] 3.5 验证：`python -m pytest -c tests/pytest.ini tests/knowledge_search -q` 全绿

## 4. 引擎退役

- [x] 4.1 删 `engines/eval/`、`engines/backend_bridge/eval/`
- [x] 4.2 改 `.linting`：删 `engines.eval` 模块块，`engines.backend_bridge.depends_on` 去掉 `engines.eval`
- [x] 4.3 删 `.agents/rules/engines/module-rules/eval.md`，同步 `engines/AGENTS.md`、`boundaries.md`、`glossary/{engines,platform}.md`
- [x] 4.4 删 `requirements.txt` 的 `deepeval`，清 `tests/AGENTS.md` 的规避说明
- [x] 4.5 验证：`python -m utils.linting` 通过；全仓 `rg -l "deepeval|engines.eval"` 为空

## 5. 前端·助手评测

- [x] 5.1 删 `evals.vue`、`eval-cases.vue`、`evals.style.css`、`components/EvalScoreCards.vue`、`helpers/eval-view.ts`
- [x] 5.2 删 4 个 spec：`eval-page`、`eval-cases-page`、`eval-view`、`eval-cases`
- [x] 5.3 收 `routes.ts` 两条路由、`index.vue` 评测入口、`api/assistants.ts` 14 个块、`constants.ts` 评测常量
- [x] 5.4 验证：`npm run typecheck` 与相关 vitest 全绿

## 6. 前端·知识库评测

- [x] 6.1 删 `EvalPanel.vue`、`EvalReport.vue`、`EvalTriggerDialog.vue`、`useEvalRuns.ts`
- [x] 6.2 收 `knowledge-search/index.vue` 的评测区与相关 import
- [x] 6.3 删/改对应 vitest 用例
- [x] 6.4 验证：`npm test` 全绿

## 7. 基线与文档

- [x] 7.1 重生成 `openspec/openapi.yaml` 与覆盖基线
- [x] 7.2 更新 `surfaces.manifest.json`、`page-matrix.md`、`style-literal-baseline.json`
- [x] 7.3 更新 `README.md`、`README.en.md`、`CHANGELOG.md` 的评测表述
- [x] 7.4 在 `assistant-model-config-hardening` 的 tasks.md 标注 2.4 / 2.5 / 5.2 作废

## 8. 收口

- [x] 8.1 `python -m run check` 全绿（含新增 `overlay-baseline`）
- [ ] 8.2 `python -m pytest -c tests/pytest.ini -m "unit or integration"` 全绿 —— **实测 392 passed / 2 failed**，失败的两条是 `tests/arch/unit/test_aligned_report_contract.py` 的渲染器契约（断言 `render.py` 等应已删除），属 `report-document-rendering` 未落地，非本变更引入，也不在本变更范围内
- [x] 8.3 归档本变更，4 个 REMOVED delta 从主规格下线
