## Why

本轮 OCR 复查在门禁、报告访问、报告结论与若干边界路径上发现了一批真实缺陷：有的会让 CI 入口静默跑全量或漏跑门禁，有的允许登录用户越权读取他人报告，有的会让失败报告显示通过或丢掉驳回原因。现在修复，避免把缺陷带入后续改动。

## What Changes

- 修复 `utils/check_gates.py`：`--only` 错名必须失败退出；前后端 profile 归属纠正；根级配置与未分类路径不再被当成纯文档跳过；`--changed` 在基线错误、无改动、git 失败三种情况下给出可区分行为；校验 profile 内门禁名。
- 下线已无调用方的旧报告读取端点 `GET /api/ai/agent-reports/{run}/{name}/`，统一走带作者可见性校验的 `/api/reports/{run}/{name}/file/`；同步 OpenAPI 基线与访问控制测试。
- 修正报告结论与分组：全部步骤未执行时不得判通过；未绑定回复归入首组，不再产出「未分阶段」分组；补充回归测试。
- 修正报告查看器：驳回说明按步骤顺序匹配；统一「通过 / 未通过 / 未执行 / 执行中」文案；概览驳回说明独立成行；尝试分组改为缓存计算。
- 收紧 AI 交互边界：`run_in_loop` 默认不再强加 600 秒超时；日志 ticket 加锁并按用户限额；discover 的 `base_url` 限定 http/https。
- 修复清空报告：孤儿目录清扫失败计入 `failed`，且不与台账条目重复计数；日志参数修正；移除已无调用方的 `detach_report_runs`。
- 修复 PATCH 保留键冲突、legacy 报告读取兜底、NUL 等控制字符放行、重建脚本备份路径漂移、字体扩展名与内容不一致等低危问题；把模型探测 PNG 生成从 view 移到 api，恢复架构守卫。
- 更新受影响的模块规则文档与前端门禁用例。

## 关联文档

无 PRD 需求编号：来自 2026-12-14 两轮 OCR 复查（`temps/ocr_session_review.txt`、`temps/ocr-session-review.txt`）的缺陷修复，属于既有能力的行为校正与硬化。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`: 补充运行中步骤的「执行中」结论文案，以及清空报告时孤儿运行目录清扫失败的计数口径。

## Impact

- 门禁与工具：`utils/check_gates.py`、`utils/rebuild_reports.py`、`.agents/rules/github.md`。
- 后端：`ai_assistant`（报告访问、agent loop、日志 ticket）、`report_generator`、`model_config`、`case_manager`、`task_list`、`shared/api_docs.py`、`openspec/openapi.yaml`。
- 引擎：`ae_harness/event/report_model.py`、`ae_harness/workflow/team.py`、`backend_bridge/reports/artifacts.py`。
- 前端：报告查看器、用例项目卡片与表格样式、表面门禁用例、字体资源。
- 测试：`tests/report/**`、`tests/ai_assistant/api/**`、`tests/model_config/api/**`、`tests/case/api/**`、`frontend/tests/report-generator/**`。
