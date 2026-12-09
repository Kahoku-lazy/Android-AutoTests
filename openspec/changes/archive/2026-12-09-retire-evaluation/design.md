## Decisions

### D1 引擎层一并退役

`engines/eval` 与 `engines/backend_bridge/eval` 的唯一消费者是本次要删的两个 service。删代码却留引擎包，等于留两个零调用模块加一个重依赖：`deepeval` 会把 `click`、`pydantic` 等传递依赖钉在运行时，且它在 `.linting` 里还占一个模块名额。本项目对死代码的审计口径是「零调用即缺陷」，因此本次一并删除，并在同一变更里同步 `.linting`、`engines/AGENTS.md`、`module-rules/eval.md`、`boundaries.md`、`glossary` 与 `tests/AGENTS.md` 的 deepeval 说明。

`.deepeval/` 是空目录且未入库，本地删除即可，不进版本库。

### D2 表先留档再 drop

7 张表（`ai_eval_cases`、`ai_eval_case_steps`、`ai_eval_scores`、`ai_eval_score_items`、`ai_eval_case_results`、`ks_eval_run`、`ks_eval_query`）以 JSON 导出到 `temps/eval_tables_backup_2026-12-09.json`（列名 + 行数据），然后由迁移 drop。

选择「留档后 drop」而不是 `SeparateDatabaseAndState` 留表：模型删掉后表在库里没有代码对应物，`makemigrations --check` 之外没有任何东西约束它，等于永久技术债；留档 JSON 已能满足「历史评分可回查」的诉求。

### D3 知识库评测的边界

删除范围限于评测闭包：`eval_corpus.py`、`eval_generation.py`、`eval_metrics.py`、`eval_runner.py`、`KsEvalRun`、`KsEvalQuery`、`/evaluations/` 两个端点、知识页评测区。

**保留** `RetrievalSettings` 与 `/api/knowledge-search/settings/`：它是检索参数（模型、top_k、阈值、切块），被检索链路与页面配置摘要条消费，与评测无关。

### D4 实施顺序

1. 留档 dump → 2. 迁移 drop 表 → 3. 后端清 api/views/urls → 4. 引擎退役与 `.linting` → 5. 前端清页面与件 → 6. 基线重生成（openapi / page-matrix / surfaces / style-literal）→ 7. 文档与术语 → 8. 全量门禁 → 9. 归档。

顺序理由：先落数据留档与迁移，避免代码删完后有人误跑 `migrate` 造成无备份的 drop。

### D5 基线重生成

- `openspec/openapi.yaml`：`python -m manage spectacular --file openspec/openapi.yaml --validate` 重生成；
- `frontend/tests/surfaces.manifest.json`：删 `ai-evals`、`ai-eval-cases` 两条 route 与 `ai-eval-case-form`、`ai-eval-target` 两条 subpage，`expectedCounts` 15→13、22→20；
- `frontend/tests/page-matrix.md`：删 2 行，计数 20→18 路由、18→16 组件，隐藏子页清单去掉两页；
- `frontend/tests/style-literal-baseline.json`：`node tests/check-style-gates.mjs --update-baseline` 自动收敛。

### D6 门禁连带

- `python -m utils.linting`：模块 21→20，`backend_bridge` 依赖去掉 `engines.eval`；
- `python -m utils.check_openapi_coverage`：基线随 openapi 重生成；
- `tests/arch/unit/test_api_path_callers.py`：删完后前端调用点 74→72、tests 70→68，仍高于下限 42 / 32，不会误报；
- `makemigrations --check` 必须在两个迁移落地后干净。

### D7 回退

代码层 `git revert` 一次提交即可恢复；数据层用 `temps/eval_tables_backup_2026-12-09.json` 写回填脚本（先建表再由迁移反向建表，再插回行）。

## Risks

1. **在途变更冲突**：`assistant-model-config-hardening` 的 2.4、2.5、5.2 三条以评测代码为目标，本变更落地后这些任务的目标不复存在，需在该变更的 `tasks.md` 里标注取消。
2. **历史数据不可恢复**：只 drop 表不留表，依赖 `temps/` dump；dump 必须先于 `migrate` 执行，写死在 tasks 顺序里。
3. **知识库侧误伤**：`RetrievalSettings` 与检索链路不能一起删，边界以 D3 为准。
