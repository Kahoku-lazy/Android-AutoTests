## Context

见 `proposal.md - Why`。设计需要的现状约束：

- 报告现在由 Python 拼整页 HTML：`engines/ae_harness/event/render.py`（1093 行）与 `render_aligned.py`（1512 行），共享 `_CSS` / `_SCRIPT` / 手绘序号 SVG 常量；`render_blocks.py` 提供 markdown / JSON 高亮的 HTML 片段。
- 数据层已分离：`AlignedRun.end()` 已写出 `<run>.aligned.json`（实测 30.9 MB），渲染器只是把它翻译成 56.1 MB 的 HTML；媒体已由 `save_media(..., as_url=True)` 落到 `.media` 目录，渲染器再把它们 base64 内联。
- 交付通道三条：前端 `fetchTaskReport → Blob → window.open`（主路径，`blob:` 下相对地址不可解析）、后端 `FileResponse` 直出、本地 `file://` 直接点开。三条都要求单文件，这正是 HTML 路线的根因。
- 台账可见性由 `backend/apps/report_generator/report_inventory.py` 从 `Task` 与 `AIAssistantMessage` 派生，不扫磁盘；`task_runner._report_locator()` 把 `report_path` 拆成 `report_run`（目录名）与 `report_name`（文件名主干）。
- 现有前端已有 `markdown-it` + `highlight.js` 渲染器与平台设计令牌，具备在平台内渲染正文的能力。
- `backend/AGENTS.md` 明确：助手日志 ticket 的附件语义保留；不恢复已退役的 csv/md 下载端点。

## Goals / Non-Goals

**Goals:**

- 报告正本从"离线 HTML 文件"换成"报告文档 + 媒体"，引擎只出数据，不再有 HTML 拼接路径。
- 平台内可直达、可刷新、可分享的报告查看页，交互能力不弱于现有 HTML（六页签、三级折叠、手绘序号、轨迹抽屉、截图放大）。
- 首屏成本与报告体积解耦：事件流分页、正文截断沿用、截图按需加载。
- 历史 165 份报告继续可看（只读归档），不做反解迁移。

**Non-Goals:**

- 不做 PDF / 打印导出，也不保留"导出单文件 HTML"按钮（需求方已确认放弃）。
- 不把报告数据搬进数据库；文档与媒体仍是文件系统产物，接口只读。
- 不改台账可见性口径（仍由任务/助手归属派生），不新增权限模型。
- 不重做报告信息架构：页签、分区层级、文案口径保持现状。

## Decisions

### D1 平台内路由页渲染，放弃单文件

报告在测试报告工作台内以查询参数 `/reports?run=…&name=…` 打开一个覆盖层视图，不是 iframe、不是 blob 标签页，也不新增独立路由。

- 备选 A（否决）：继续生成 HTML，用 iframe 嵌进平台 —— 等于保留全部旧产物，问题原样留着。
- 备选 B（否决）：服务端返回 HTML 片段由平台插入 —— 仍是引擎拼 HTML，`v-html` 面积更大、更难测。
- 备选 C（否决）：把整份报告塞进 Markdown 渲染 —— 丢折叠、丢时间轴、丢抽屉。

代价：报告一旦离开平台就打不开。需求方已确认这条（不再管理离线分析的 HTML），历史报告用归档兜底。

### D2 一份报告 = 一份 `agent-report/1` 文档 + 一组媒体文件

文档字段见 `report-document-viewer` 的"报告产物是文档而不是 HTML"。要点：

- 文档**只放视图模型**：截断后的入参/结果（沿用 400/600 字）、已计算好的分组与角色块、事件行已映射好 CSS 类与中文标签；不放原始 30 MB 事件流全文。
- 事件流单独存：文档携带 `event_count` 与 `events_digest`（按类型计数），明细仍从 `.jsonl` / raw 记录按游标页读取，接口侧做映射。
- 截图只存 `media/{key}` 相对键，文档不含 base64。
- 顶层 `schema` 必填；未知版本前端降级提示，不白屏。

### D3 接口按"段"拆分，事件走游标

`GET /api/reports/{run}/{name}/document/?part=<meta|report|trace|events|raw>`：

| part | 内容 | 预估大小 |
| --- | --- | --- |
| `meta`（默认） | 任务、结论、统计、token、页签可用性 | 数 KB |
| `report` | 子目标、角色块、步骤（含截断正文） | 数十 KB ~ 数 MB |
| `trace` | spans、调用列表与四页签文本 | 数百 KB |
| `events` | 一页事件（`cursor` + `limit`） | 单页上限内 |
| `raw` | 记录原文入口与文档定位 | 数 KB |

- 备选（否决）：一次返回整份文档 —— 30 MB JSON 首屏解析，实测磁盘上已有这份数据的代价，没必要让浏览器再吃一遍。
- 事件分页在接口侧从 `.jsonl` 流式读、按 `limit` 截断，不回传全文；`limit` 上限遵守 `platform-load-budget`。

### D4 媒体走鉴权接口，路径两面夹

`GET /api/reports/{run}/{name}/media/{key}/`：

- `key` 只允许 `[A-Za-z0-9._-]+`，且解析后必须仍在 `{run}/{name}` 的媒体目录内（`resolve()` 后 `is_relative_to`）。
- 报告可见性复用台账口径；不可见返回 404（不区分"不存在"与"无权"，避免探测）。
- 响应带 `Cache-Control: private, max-age=86400` 与 `ETag`，刷新报告页不重复拉图。

### D5 `view_kind` 由落盘后缀推断，不改库、不迁历史

台账行不新增字段：

- 同名 `.report.json` 存在 → `view_kind=document`；
- 只有 `.html` → `view_kind=legacy_html`；
- 两者都不存在 → 该行照常出现但点击给"报告不存在"（保持现有"文件缺失可读提示"）。

理由：历史 165 份文件零迁移；新运行天然是 document；不需要迁移脚本，也没有回填窗口。

### D6 引擎：新增 `report_model.py`，删三个渲染模块

- `report_model.build_aligned_report(document) -> dict` 与 `build_run_report(record) -> dict` 两个入口，产出同一 schema；SOP/智能体/goal/team 四条收尾都调它。
- 删除 `render.py` / `render_aligned.py` / `render_blocks.py`、`step_extras`、`vendor/echarts.min.js`；`_ORDINAL_GLYPHS` 与渐变定义迁到前端常量。
- `record.html_path` 语义改为"报告文档路径"（字段名保留，减少跨模块改动面；类型仍是 `Path`）。调用方（`backend_bridge/{session,bound_sop}.py`、`workflow/{team,goal}.py`、`workflow/sop/runner.py`）只改"写什么"，不改"写哪"。
- 备选（否决）：新增 `report_json_path` 并保留 `html_path` —— 两个字段同时存在会让调用方继续写 HTML，退役不彻底。

### D7 前端：新增 `modules/report-viewer`，复用平台令牌

- 视图挂在 `report-generator` 模块内（`viewer/index.vue`），由工作台按 `run`、`name` 查询参数打开，不新增路由，避免工作台文件继续膨胀。
- 视觉：页头复用 `WorkbenchHeader`，统计复用 `KpiCard`，正文沿用现有报告视觉（三层折叠、手绘序号、三档字号）但用平台令牌实现；不再有独立左栏与分割条（原左栏信息进页头与概览页签）。
- Markdown / JSON 用平台既有 `renderMarkdown` 与 `highlight.js`；JSON 折叠沿用 `details` 交互。
- 手绘序号：前端常量 `ORDINAL_GLYPHS` + 共享 `<defs>`，一份报告只渲染一次 defs。
- 备选（否决）：继续用内联 Vue 单文件（`temps/vue-report-poc` 那套）—— 平台内渲染不需要单文件约束，用 SFC 才拿得到类型检查、`scoped` 样式与既有测试工具。

### D8 灰度：服务端不设开关，按"行"灰度

- 文档接口与查看页先上线，此时新运行仍写文档 + 旧 HTML（影子期）。
- 切换点只在引擎：停写 HTML 一行代码；回滚同样一行。旧行永远走 `legacy_html`，不受影响。

### D9 查看页单独一套蓝白语义令牌

查看页不复用工作台的暖色纸面，而是走蓝白：在 `tokens/report-generator.css` 里追加一组 `--rv-*` 语义令牌（`--rv-surface / --rv-surface-2 / --rv-canvas / --rv-line / --rv-line-soft / --rv-brand / --rv-brand-soft / --rv-text / --rv-text-2 / --rv-shadow`），值全部引用 T0 颜色原子（`--color-white`、`--color-blue-89/82/53/42`、`--color-indigo-13`），不新增色值、不改令牌登记表。

消费侧用 `.report-viewer` 前缀覆盖共享组件（页头、页签、按钮）的观感；台账工作台仍用原有 `--app-*`，两者互不影响。

- 备选（否决）：新建 `tokens/report-viewer.css` —— 样式门禁要求模块令牌文件与 `modules/<mod>/routes.ts` 页根一一对应，查看页不是独立模块，新建文件会直接失败。
- 备选（否决）：在模块 CSS 里直接写蓝白色值 —— 违反「真值只落在令牌层」。

## 模块防火墙自检

- **跨 App import**：`report_generator` 继续只读 `Task` / `AIAssistantMessage` Model（沿用 `report_inventory.py` 现有读法），新增的报告文档/媒体读取放在 `ai_assistant` 的 `api.py`，由 `report_generator` 或新增视图调用，不 import 其 service。
- **写操作**：本设计不新增任何 INSERT/UPDATE/DELETE；报告产物是文件，不是表。
- **前端**：不直连数据库，报告页只读；查看页不发写请求。
- **engines**：仍零 `apps.*` / `django.*` 依赖；只新增数据结构与文件写出，不引入后端类型。
- **新增跨模块依赖**：`task_list` / `bug_manager` 的报告入口需要知道 `view_kind` —— 由台账/任务结果字段携带，不让它们各自读盘判断。

## Risks / Trade-offs

- [30 MB 文档首屏] → 分段接口 + `report` 段只含截断正文 + 事件游标分页；验收用最大那份报告测首屏。
- [事件流接口从 `.jsonl` 反复扫] → 按字节偏移做游标缓存（进程内 LRU，不落库），并给 `limit` 上限。
- [删除渲染器影响 goal/team 收尾] → P2 前先跑通四条收尾路径的文档产出；影子期用同一份记录对比新旧产物。
- [历史 `view_kind` 判定误伤] → 判定只看同名后缀，优先级 `report.json` > `html`；两者皆无时不隐藏行（现有缺失提示兜底）。
- [视觉漂移：平台令牌 vs 原 `_CSS`] → 以 `temps/vue-report-poc` 为视觉基线做逐页对比，字号只用三档。
- [媒体接口被用来遍历目录] → 白名单 key + `is_relative_to` + 404 统一响应 + 越权用例。
- [报告页失去左栏拖拽] → 已确认取舍：左栏信息进页头与概览页签，报告页不再自建分栏；确需对比阅读时用平台 `frontend-split-pane`。
- [未知 schema 版本] → 显式降级提示，且文档接口返回 `schema` 字段供前端判断。

## Migration Plan

1. **P0 影子期（不改行为）**：新增 `report_model` 与文档落盘，同时保留旧 HTML；对同一份对齐记录做新旧产物对照（逐页签截图对比）。
2. **P1 只读上线**：新增文档/媒体/事件接口与报告查看页；台账行开始带 `view_kind`，但 `document` 行暂时仍可回旧通道查看。
3. **P2 切默认**：引擎停写 HTML；`document` 行默认进查看页；`legacy_html` 行走归档通道。
4. **P3 收口**：删除三个渲染模块、`step_extras`、`vendor/echarts.min.js` 与相关测试；更新 `.agents/docs/`。

**回滚**：P2 的回滚是把引擎恢复为写 HTML（一个提交），台账随后缀自动回到 `legacy_html`；P0/P1 的回滚是删接口与路由，不影响既有行为。

## Open Questions

- 事件流单页条数与首屏预算的最终取值，实施时按 `frontend-page-load-budget` 与最大报告实测确定，不改变本设计的分段方式。
- 是否需要把"原始记录"页签的全文下载做成独立接口（当前设计只给定位与入口），可在 P1 观察使用情况后决定。
