## Why

报告现在是 Python 拼字符串产出的 30–135 MB 单文件 HTML，前端取文本转 `Blob` 再新开标签页查看；同一份内容在磁盘上以 `.aligned.json`（30.9 MB）与 `.html`（56.1 MB）双份存在，既难维护（`render.py` + `render_aligned.py` 共 2605 行拼串、两套渲染器已漂移），也无法交互（不能搜索、筛选、复用平台设计系统）。需求方已决定：**测试报告不再管理离线分析的 HTML，改为自建（数据 + 平台 Vue 渲染）**。

## What Changes

- **BREAKING**：报告产物从 `*.html` 改为 `*.report.json`（schema `agent-report/1`）。`HtmlReportRenderer`、`AlignedReportRenderer` 及 `render_blocks` 的 Python 接口消失，调用方改为"写文档"；磁盘上不再有报告 HTML。
- engines：新增报告文档构建（从 `RunRecord` 与 aligned document 归一），删除 2605 行拼串、`step_extras` 机制与 `vendor/echarts.min.js`（全仓无引用）；手绘序号 SVG 迁到前端。
- backend：新增三个接口——报告文档（分段）、报告媒体（按需、鉴权）、事件分页；`GET /api/reports/` 每行新增 `view_kind`（`document` / `legacy_html`），旧行继续按 HTML 归档只读。
- frontend：报告在工作台内以 `/reports?run=&name=` 打开覆盖层视图（不新增路由），复用平台设计令牌与既有 doodle 组件；不再把报告当附件新开标签页；旧版行保留原 blob 只读入口。
- 媒体交付：文档只存相对引用，截图经鉴权接口按需加载，不再 base64 内联进报告。
- 历史数据：不做反解迁移。已有 165 份 HTML 原地保留，列表标"旧版"，可继续 blob 打开；新报告走新路。

## 关联文档

无关联 PRD。来源：需求方 2026-12-03 直接指令「测试报告不再管理离线分析的 html，采用这种方式自建报告」；评估稿 `temps/report-vue-方案.md`、可运行原型 `temps/vue-report-poc/`（28 项 DOM 断言通过）。

## Capabilities

### New Capabilities

- `report-document-viewer`: 报告文档的产出契约（schema `agent-report/1`）、读取接口（文档 / 媒体 / 事件分页）与平台内渲染契约（页签、三级折叠、手绘序号、轨迹、事件流、旧版归档只读）。

### Modified Capabilities

- `report-ai-task-list`: 列表来源与行打开方式改变——从"一行对应一份已生成 HTML"改为"一行对应一份报告文档或旧版 HTML 归档"，行打开改为平台内查看页。
- `ae-harness-report-render`: 报告呈现契约整体迁出引擎。三层分区、手绘序号、字号三档、左侧栏、轨迹页、页签、块映射等需求由 `report-document-viewer` 承接；本能力的 HTML 渲染实现需求退役。
- `ae-harness-sop-report`: "打开一次 SOP 运行产出的 HTML"的验收改为打开报告文档。
- `backend-bridge-agent`: 运行产物从"JSONL 与 HTML 同目录"改为"JSONL 与报告文档同目录"。
- `backend-bridge-sop`: 一次 SOP 运行的产物第 4 类从 `.html` 改为 `.report.json`；中断补齐的收尾从"渲染 HTML"改为"写报告文档"。
- `assistant-thread-log`: 每一轮同时写 JSONL 与 HTML 改为写 JSONL 与报告文档；打开行为改为平台内查看。
- `assistant-log-ticket`: ticket 只服务旧版 HTML 归档的附件语义，新报告不再换票。
- `ai-task-list`: 任务行「报告」入口从打开 HTML 改为进入平台内报告页。
- `bug-ticket-management`: BUG 单「查看报告」从打开 HTML 改为进入平台内报告页，且不再回读 HTML 补全步骤。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（engines） | 删除 `ae_harness/event/render.py`、`render_aligned.py`、`render_blocks.py`、`vendor/echarts.min.js`；新增 `ae_harness/event/report_model.py`；改 `record.py`（`html_path` 语义）、`aligned.py`；改 `backend_bridge/{session,bound_sop}.py`、`workflow/{team,goal}.py`、`workflow/sop/runner.py` 的收尾写盘 |
| 代码（backend） | `ai_assistant`（报告定位与读取）、`report_generator`（台账行与 `view_kind`）、`task_list`（`_report_locator` 与任务行报告入口）、`bug_manager`（查看报告链接）、新增报告文档/媒体/事件分页视图与 URL |
| 代码（frontend） | 新增 `modules/report-generator/viewer/`（覆盖层视图 + 组件 + 样式）；改 `modules/report-generator`（行打开、旧版标记）、`modules/task-list`、`modules/bug-manager`、`modules/ai-assistant` 的报告入口 |
| API | 新增报告文档/媒体/事件分页三个 GET；`GET /api/reports/` 行结构新增 `view_kind`；旧 HTML 内容端点降级为旧版归档专用 |
| 磁盘 | 新运行目录不再产 `*.html`；`*.report.json` 与 `*.report.media/` 同目录；旧目录保持原样 |
| 测试 | 改写三个引用渲染器的架构测试（`test_aligned_report_contract`、`test_sop_report_contract`、`test_report_render_blocks`）为文档契约断言；补文档模型单测、文档/媒体接口的鉴权与越权用例、查看页组件测试；更新受影响的任务行/缺陷单用例 |
| 文档 | 同步更新 `.agents/docs/engines.md`、`.agents/docs/glossary/platform.md` 中"报告"的定义与产物口径 |
