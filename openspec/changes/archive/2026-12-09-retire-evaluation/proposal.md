## Why

平台有两套评测闭环，都没有外部消费者，维护成本却一直在付：

- **平台助手评测**：2 个前端页面 → 8 个 HTTP 端点 → 2 个 service 模块 → 5 张 `ai_eval_*` 表；引擎侧另有两个包（`engines/eval`、`engines/backend_bridge/eval`）只服务于此，还把 `deepeval` 这个重依赖（并钉住 `click<8.4`）带进运行时。发布链路明确不读评分，删掉不影响发布。
- **知识库自动评测**：`/api/knowledge-search/evaluations/` 两个端点、`ks_eval_*` 两张表、四个 `eval_*.py` 模块与知识页评测区，同样是自循环。

需求方决定两套一并退役：评测不再作为平台能力保留；历史数据留档后删表，代码与规格同步下线。

## What Changes

- **BREAKING**：4 个能力整体退役（`assistant-eval-score`、`frontend-eval-pages`、`engines-eval-dashboard`、`knowledge-auto-eval`），共 10 个 HTTP 端点下线（助手 8 条 + 知识库 2 条）。
- **后端·助手**：删 `services/eval_scores.py`、`services/eval_suite.py`；删 5 个 `AssistantEval*` 模型；清 `api.py` / `views_drf.py` / `urls.py` / `shared/api_docs.py`；新增迁移 drop 5 张表。
- **后端·知识库**：删 `eval_corpus.py`、`eval_generation.py`、`eval_metrics.py`、`eval_runner.py`；删 `KsEvalRun`、`KsEvalQuery` 模型；清 `api.py` / `views.py` / `urls.py`；新增迁移 drop 2 张表。
- **引擎**：删 `engines/eval`、`engines/backend_bridge/eval`；移除 `deepeval` 依赖；同步 `.linting`、`engines/AGENTS.md`、`module-rules/eval.md`、`boundaries.md`、`glossary`、`tests/AGENTS.md`。
- **前端·助手**：删 `evals.vue`、`eval-cases.vue`、`evals.style.css`、`EvalScoreCards.vue`、`helpers/eval-view.ts` 与 4 个 spec；收 `routes.ts` / `index.vue` / `api/assistants.ts` / `constants.ts`。
- **前端·知识库**：删 `EvalPanel.vue`、`EvalReport.vue`、`EvalTriggerDialog.vue`、`useEvalRuns.ts` 与相关 spec；收 `knowledge-search/index.vue` 的评测区。
- **数据**：先把 7 张表导出到 `temps/` 留档，再执行 drop 迁移（历史评分与题库不可恢复）。
- **规格**：4 个能力以 REMOVED 下线；`ai-assistant-workbench` 与 `frontend-doodle-subpage-nav` 随页面删除收敛。
- **不做**：知识库检索配置（`RetrievalSettings`、`/api/knowledge-search/settings/`）保留——它是检索参数，不是评测。

## Capabilities

### Removed Capabilities

- `assistant-eval-score`: 助手评分的两项指标、历史对比、真题集与判分用量入账全部下线。
- `frontend-eval-pages`: 评测页与题库页的版式、口径、二次确认等前端契约随页面删除。
- `engines-eval-dashboard`: 引擎侧评测语义、裁判模型、方法枚举与看板产出全部下线。
- `knowledge-auto-eval`: 合成评测集、指标口径、运行生命周期、用量入账与知识页评测区全部下线。

### Modified Capabilities

- `ai-assistant-workbench`: 配置模式不再保留「评测」入口。
- `frontend-doodle-subpage-nav`: 评测页与题库页的面包屑要求随页面删除。

## Impact

| 面 | 影响 |
|---|---|
| 接口 | 下线 10 条：`/api/ai/eval-*` 8 条、`/api/knowledge-search/evaluations/` 2 条 |
| 数据 | drop 7 张表：`ai_eval_{cases,case_steps,scores,score_items,case_results}`、`ks_eval_{run,query}` |
| 引擎 | 少 2 个包、少一个重依赖 `deepeval`；`.linting` 模块数 21→20 |
| 前端 | 少 2 条路由、2 个页面组件、7 个前端件 |
| 规格 | 4 个能力下线、2 处收敛 |
| 回退 | `git revert` 可还原代码；数据需用 `temps/` 下的 dump 回填 |

## 关联文档

- 来源：需求方 2026-12-09 会话，先确认「平台助手评测整体删掉」，随后追加「知识库自动化评测删掉」。
- 相关既有规格：`assistant-eval`（发布不读评分的口径仍成立，本次不改；「不再有评测门」的表述依然为真）。
