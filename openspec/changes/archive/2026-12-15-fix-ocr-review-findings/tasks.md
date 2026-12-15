## 1. 门禁工具

- [x] 1.1 `utils/check_gates.py`：`--only` 未知门禁无条件 exit 2，只打印一次错误；`--profile` 与 `--changed` 产出的门禁名统一对账。验证：`--only nope --dry-run` 输出一次错误后 exit 2；`--profile all --dry-run` 恢复全量 37 条。
- [x] 1.2 `utils/check_gates.py`：`vue-file-size` / `mock-data` 移入 `frontend` profile，`backend` profile 移除。验证：`--profile frontend` 16 条含两项，`--profile backend` 13 条不含。
- [x] 1.3 `utils/check_gates.py`：`changed_paths` 返回 git 错误；`--changed` 区分基线错误、真无改动与正常改动。验证：无改动返回空门禁并 exit 0；模拟 git 错误返回可读错误；未知 profile 仍 exit 2。
- [x] 1.4 `utils/check_gates.py`：根级配置显式归类，未分类非文档路径回退全量；`utils/**` 覆盖三套 profile。验证：`.linting` → backend，`ruff.toml` / `requirements.txt` → backend+engines，`openspec/openapi.yaml` → backend+touches_api，未知 `*.toml` → 全量回退。
- [x] 1.5 更新 `.agents/rules/github.md` 的 `--changed` 与 profile 说明。
- [x] 1.6 验证：`--only nope --dry-run` exit 2；`--changed HEAD --dry-run` 在无改动场景返回 0 门禁；根级配置路径不再得到空 profile。

## 2. 报告访问与结论

- [x] 2.1 删除 `AgentReportView`、旧路由与 `api_docs` 资源名；旧路径测试改为断言 404。验证：`tests/ai_assistant/api/test_agent_reports.py` 通过。
- [x] 2.2 重生成 `openspec/openapi.yaml` 基线。验证：`openapi-schema` / `openapi-coverage` 通过，基线只删除旧路径。
- [x] 2.3 `report_model._verdict_of_checks`：全部未执行返回失败结论。验证：`test_all_unrun_steps_fail_verdict` 通过，`meta.ok=false`、结论「未完成：1 步未执行」。
- [x] 2.4 `report_model.resolve_step_of` / `_aligned_phases`：补 reply_ids 回退，未绑定块并入首组。验证：`test_unbound_replies_merge_into_first_step_group` 通过，分组数等于步骤数。
- [x] 2.5 `ReportLegacyView` 捕获读取异常返回 404。验证：`test_non_utf8_legacy_file_is_404` 通过。
- [x] 2.6 `report_documents` 与 `artifacts` 的路径段校验拒绝非可打印字符。

## 3. 报告查看器

- [x] 3.1 新增共享状态文案 helper，统一 `passed` / `failed` / `unrun` / `running`。
- [x] 3.2 `ReportTree.vue` 用状态步骤序号匹配驳回说明，`attemptGroups` 改 computed 缓存。验证：带 `· 第 N 步` 后缀的用例显示驳回原因。
- [x] 3.3 `OverviewPanel.vue` 使用共享文案，`running` 显示「执行中」，驳回说明独立成行。
- [x] 3.4 前端报告用例补「subject 带步骤后缀」「running」「概览驳回说明」覆盖。验证：`npm run typecheck` 通过；`npx vitest run tests/report-generator/p0/report-viewer.spec.ts` 19/19 通过。

## 4. AI 对话、模型与用例接口

- [x] 4.1 `run_in_loop` 默认 timeout 改为 `None`。验证：`tests/ai_assistant/api/test_assistant_threads.py` 通过。
- [x] 4.2 `log_ticket` 加锁、按用户限额，调用方传 `user_id`。验证：`test_per_user_ticket_limit_does_not_block_other_users` 通过，既有 ticket 用例全绿。
- [x] 4.3 `ModelDiscoverSerializer` 校验非空 `base_url` 为 http/https。验证：`test_discover_rejects_non_http_base_url` 通过。
- [x] 4.4 `edit_row` 解包前剔除保留键。验证：`test_edit_row_ignores_reserved_body_keys` 通过，PATCH 带 `include_all` 不产生 500。
- [x] 4.5 `team.py` 结论回调异常记录 warning。

## 5. 清空报告与工具

- [x] 5.1 `artifacts.clear_reports` 支持跳过台账目录，`ReportClearAPIView` 合并孤儿失败计数；修正日志参数。验证：`test_clear_counts_orphan_cleanup_failure` 通过，既有清空用例 13/13 通过。
- [x] 5.2 补孤儿目录删除失败的 API 用例；既有清空用例不回归。
- [x] 5.3 移除无调用方的 `detach_report_runs`。
- [x] 5.4 `rebuild_reports` 锚定仓库根并按源根区分备份键。
- [x] 5.5 `ProjectList` 使用 `case_limit`，`ProjectSheet.style.css` 收窄表格选择器。
- [x] 5.6 字体资源重命名为 `.ttf` 并更新 `fonts.css`。验证：`font-rules` 通过。
- [x] 5.7 报告测试隔离：`tests/report/conftest.py` autouse fixture 把 `REPORT_ROOT` / `ASSISTANT_LOG_ROOT` 指向 `tmp_path`，并给清空台账用例补显式 `REPORT_ROOT` 隔离。验证：`tests/report` 43 条通过，测试运行不再触碰真实 `logs/agents/backend_bridge`。

## 6. 验证与收尾

- [x] 6.1 后端受影响测试：`tests/report`、`tests/ai_assistant/api`、`tests/model_config/api`、`tests/case/api`、`tests/arch` 共 408 条通过；前端报告查看器 19 条用例通过。
- [x] 6.2 前端：`npm run typecheck`、`--profile frontend` 16 条门禁全部通过。
- [x] 6.3 门禁：`python -m run check` 34/34 阻塞项通过，3/3 告警项通过；`engines` profile 6 条通过。
- [x] 6.4 `openspec validate fix-ocr-review-findings --strict` 通过；docstring 检查 0 error。
- [x] 6.5 架构守卫：`tests/arch` 237 条全部通过；顺带把模型探测 PNG 生成从 view 移到 `model_config/api.py`，消除 `Image.new(...).save` 的既有误报。
