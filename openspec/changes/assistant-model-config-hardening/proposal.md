## Why

OCR 对 `backend/apps/ai_assistant` 与 `backend/apps/model_config` 做了整文件扫描（31 个文件），发现 2 条 critical 与 20 条 high：日志 ticket 可匿名签发、报告读取存在路径穿越；发布/编号/revision/评测/附件等多处写操作是 check-then-act，缺少事务或原子更新；模型配置 PATCH 只校验请求字段、不校验合并后的配置。这些问题会让未授权用户读到报告、并发写入互相覆盖、配置在运行期才失败，需要先立单固化修复边界。

## What Changes

- **BREAKING**：日志 ticket 签发改为必须登录，并校验线程/助手可见性；匿名换票不再可用。
- 报告读取以 `REPORT_ROOT` 为唯一 containment 基准，校验 `run`/`name` 不含分隔符与 `..`，并补作者/可见性校验。
- 助手编号、名片/工作流 revision、发布版本、发布状态改为数据库原子操作或事务内 `select_for_update()`；`IntegrityError` 分类上报，不再统一误报为“编号冲突”。
- 评测评分、子项、套件、账单改为同一事务；`target_id` 做路径 containment；套件评分归属实际调用者，不再硬编码 `owner_id="1"`。
- 对话线程发送/取消改为单飞与条件更新，取消终态不可被 worker 回写；事件循环修复就绪信号、关闭与 `.result()` 超时。
- 附件/头像解码增加像素/字节上限并捕获 `DecompressionBombError`；附件认领与落盘失败清理改为原子/可回滚。
- 模型配置 PATCH 以“合并后的配置”做校验：provider 与 `api_key_env` 配对、`model_kind` 生效值、`dimensions`/`base_url` 联动；discover 缺字段返回 400 而不是 500。
- 清理 `assistant_threads.__all__` 中不存在的 `create_thread`。

## 关联文档

无关联 PRD。来源：OCR 全量扫描 + `dev_docs/DEV_TEST/OCR-助手与模型配置-后台代码-审查报告.md`。本单只覆盖该报告的 **2 critical + 20 high**；27 medium 与 7 low 不在本单。

## Capabilities

### New Capabilities

- `assistant-model-config-hardening`: 平台助手与模型配置后端的访问控制、写操作原子性、配置合并校验、线程/附件生命周期与评测落库不变量。

### Modified Capabilities

- `report-ai-task-list`: 历史 HTML 报告读取通道从 `GET /api/ai/agent-reports/{run}/{name}/` 迁到 `GET /api/reports/{run}/{name}/file/`，并补作者可见性与路径 containment；台账列与行字段不变。

## Impact

| 面 | 影响 |
|---|---|
| 代码 | `backend/apps/ai_assistant/`（`views_drf.py`、`api.py`、`services/{assistant_threads,assistant_cards,assistant_attachments,eval_scores,eval_suite,agent_loop,log_ticket}.py`）、`backend/apps/model_config/{serializers,views,api}.py` |
| API | ticket 签发从匿名变为需登录；report 读取新增作者校验；discover 缺字段从 500 变 400；并发发布/编辑从静默覆盖变为冲突响应 |
| DB | 不新增表、不改现有字段；本单不含索引类 medium 项 |
| 测试 | 补充 `tests/ai_assistant/**`、`tests/model_config/**` 的鉴权、路径穿越、并发、事务回滚、partial update 用例 |
| 文档 | 实施时同步更新 `.agents/docs/` 中涉及的访问控制与配置更新口径 |
