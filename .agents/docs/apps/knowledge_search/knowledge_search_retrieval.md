# knowledge_search · 检索 / 评测 / 设置

> 归属模块：`backend/apps/knowledge_search` ｜ 类型：模块功能开发说明
> 代码真相源：`backend/apps/knowledge_search/urls.py`、`api.py`、`retrieval.py`、`eval_runner.py`、`models.py`
> 上级约束：`backend/AGENTS.md` ｜ 模块索引：`backend/apps/AGENTS.md`

## 职责

知识模块的**检索面与评测面**，四张表：

| 表名 | 模型 | 说明 |
| --- | --- | --- |
| `ks_modules` | `KnowledgeModule` | 知识模块：名称、描述、数据目录、启用开关 |
| `ks_retrieval_settings` | `RetrievalSettings` | 检索设置：单例行；`embedding_model` 外键指向 `model_config.AIModelConfig`（只读消费，删除时 PROTECT） |
| `ks_eval_runs` | `KsEvalRun` | 评测批次：状态、进度、阶段、指标 |
| `ks_eval_queries` | `KsEvalQuery` | 评测查询：单条查询的命中与指标明细 |

模块清单**落库**（`ks_modules`），旧的 `registry.py` 已删除。

## 接口（`/api/knowledge-search/`，全部带尾斜杠）

7 条路径、11 个「方法 + 路径」组合；表里没列的方法会返回 405，不要按它写前端。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `settings/` | 读检索设置 |
| PUT | `settings/` | 写检索设置（**没有 PATCH**） |
| GET | `modules/` | 模块列表 |
| POST | `modules/` | 新建模块 |
| PATCH | `modules/<int:pk>/` | 更新模块（**没有 GET**，详情走列表） |
| DELETE | `modules/<int:pk>/` | 删除模块 |
| POST | `modules/<int:pk>/index/` | 为模块建索引 |
| POST | `query/` | 检索查询 |
| GET | `evaluations/` | 评测批次列表（`?module=` 过滤） |
| POST | `evaluations/` | 发起评测 |
| GET | `evaluations/<int:pk>/` | 评测批次详情 |

## 写库与生命周期

- 写操作一律经 `api.py`：`create_module` / `update_module` / `delete_module` /
  `save_retrieval_settings` / `create_eval_run` / `mark_eval_running` / `set_eval_progress` /
  `set_eval_phase` / `add_eval_query` / `finish_eval_run`。
- **评测批次状态机在 `api.py`**，执行体在 `eval_runner.py`；同一模块同时只允许一个运行中的批次
  （`api.running_eval_run()` 判重，冲突返回 409 `EvalRunningConflict`）。
- 检索实现（分块、嵌入、召回）在 `retrieval.py`。

## 待偿债权（如实登记，勿当成已合规）

**View 编排未下沉（审计 R-4）**：`views.py` 直接编排 `api` / `retrieval` / `eval_runner`，
并两处直接读跨 App Model——`AIModelConfig.objects.filter(...)`（`views.py:32`、`:198`）。
跨 App **读** Model 按 `backend/AGENTS.md` §1.1 是允许的，所以这不是违规；
但「编排逻辑留在 View」属于技术债，收敛方向是把编排挪进 `api.py`。改动该模块时**不要**继续加厚 View。

## 关单附加项

```
[ ] python manage.py check
[ ] python manage.py makemigrations --check
[ ] python -m pytest -c tests/pytest.ini tests/knowledge_search -q
[ ] python manage.py spectacular --validate
```

全局关单清单见 `backend/AGENTS.md` §3；命令全集见
[../self_test_and_checks.md](../self_test_and_checks.md)。
