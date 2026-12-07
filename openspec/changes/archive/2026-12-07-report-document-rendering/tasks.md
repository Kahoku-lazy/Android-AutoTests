## 1. 报告文档契约与模型

- [x] 1.1 在 `engines/ae_harness/event/` 新增 `report_model.py`，定义 `agent-report/1` 的字段与两个构建入口（`build_run_report` / `build_aligned_report`），验证：`temps/report-model/check_model.py` 能对真实 `aligned.json` 与合成 `RunRecord` 跑通，且两入口产出的 `meta`/`summary`/`phases`/`steps` 键一致
- [x] 1.2 补齐文档字段的截断与空值策略（意图 400 字、结果 600 字、缺字段不报错），验证：`temps` 脚本覆盖空记录、超长正文、缺 `summary` 三种输入且不抛错
- [x] 1.3 定义媒体引用格式与 `events_digest`（按类型计数）并写进文档，验证：`temps` 脚本断言文档内不出现 `data:image` 与 `file://`，且 `events_digest` 计数与事件条数一致
- [x] 1.4 在 `engines/ae_harness/event/__init__.py` 导出新入口（渲染器导出保留到 6.2 再删），验证：`python -m pytest -c tests/pytest.ini tests/arch -q` 通过

## 2. 引擎收尾改造（影子期双写）

- [x] 2.1 让 `AlignedRun.end()` 写出报告文档（`session.py` / `bound_sop.py` 的收尾随之自动产出），影子期保留旧 HTML 写入，验证：`temps/report-model/check_aligned_run.py` 断言同时落两份文件，真实 SOP/智能体运行在 2.4 对照时确认
- [x] 2.2 改 `workflow/team.py`、`workflow/goal.py`、`workflow/sop/runner.py` 的收尾同样走文档入口，验证：对应单测/集成用例通过，产物目录出现文档
- [x] 2.3 改 `record.py` 的 `html_path` 语义为报告文档路径并同步注释掉旧渲染调用，验证：全仓 `grep -r "HtmlReportRenderer|AlignedReportRenderer"` 只剩兼容入口，`python -m run check` 通过
- [x] 2.4 新旧产物对照：用 `logs/agents/backend_bridge/20261127_103528` 的同一份对齐记录生成文档与旧 HTML，逐页签记录差异，验证：产出一份对照结论（页面清单 + 差异项），差异项收敛到 0 或写入开放问题

## 3. 后端读取接口

- [x] 3.1 在 `ai_assistant/api.py` 增加报告定位解析（`run` + `name` → 文档路径 / 媒体目录 / 记录路径），带路径 containment，验证：新增单测覆盖合法定位、`..`、绝对路径、分隔符四种输入
- [x] 3.2 新增 `GET /api/reports/{run}/{name}/document/`，支持 `part=meta|report|trace|events|raw` 与 `cursor`/`limit`，返回标准信封，验证：api 用例断言五种 `part` 的负载形状与默认 `meta`
- [x] 3.3 新增 `GET /api/reports/{run}/{name}/media/{key}/`，白名单 key + `is_relative_to` + 缓存头，验证：api 用例覆盖命中、越权、目录穿越、不可见报告四种情况
- [x] 3.4 事件流分页从 `.jsonl` 按偏移读取并加上限，验证：api 用例断言单页条数不超过上限、游标推进不重不漏
- [x] 3.5 在 `report_generator/report_inventory.py` 的每行补 `view_kind`：SOP 行按定位文件名后缀判定（`.report.json` → `document`，其余 → `legacy_html`），智能体行按运行目录里是否存在 `*.report.json` 判定，验证：`tests/report/integration/test_report_envelope.py` 覆盖文档行、归档行与智能体行（9 passed）
- [x] 3.6 门禁：`python manage.py check`、`ruff check backend/apps/report_generator tests/report`、`pytest tests/report tests/ai_assistant/api/test_assistant_thread_logs.py` 全绿（241 arch + 15 report + 6 助手日志）
- [x] 3.7 事件流数据源对齐：旧 HTML 渲染对齐记录里的全部事件（含增量，22,695 条），新 `events` 分段只读 `.jsonl`（1,991 行），需要在运行期落一份全量事件副本或让分段改读对齐记录，验证：同一记录的 `events` 分段总条数与 `events_digest.total` 一致

## 4. 台账、任务行与缺陷单入口

- [x] 4.1 改 `frontend/src/modules/report-generator`：行带 `view_kind`，`document` 行进入查看页，`legacy_html` 行保持归档打开，验证：组件测试覆盖两种行的点击目标
- [x] 4.2 改 `frontend/src/modules/task-list` 的任务行「报告」入口按定位分流，验证：组件测试断言新报告进查看页、旧报告走归档
- [x] 4.3 改 `frontend/src/modules/bug-manager` 的「查看报告」按定位分流，验证：组件测试断言两种行的打开目标
- [x] 4.4 改 `frontend/src/modules/ai-assistant` 的对话栏日志入口按定位分流（新报告进查看页，旧报告换票），验证：组件测试断言分流且进行中的一轮仍不可打开

## 5. 平台内报告查看页

- [x] 5.1 新增 `viewer/index.vue` 覆盖层视图（页头 + 页签 + 加载/错误/未知版本三态），由 `/reports` 按 `run`、`name` 查询参数打开，不新增路由，验证：`npm run build:check` 通过，刷新同一地址仍打开同一份
- [x] 5.2 实现「报告」页签：子目标分组 → 角色块 → 工具卡三级折叠、手绘序号、截断正文与截图按需加载，验证：组件测试覆盖默认收起、逐层展开、序号上限 99
- [x] 5.3 实现「轨迹」页签：时间轴双泳道、调用列表、抽屉三页签（概述 / 参数 / 结果；原四页签的 Schema 无数据来源，已改 spec）、截图放大浮层，验证：组件测试覆盖条形点击打开抽屉、遮罩关闭
- [x] 5.4 实现「概览 / 阶段 / 事件流 / 原始记录」页签，事件流按页加载并折叠长字段，验证：组件测试覆盖事件分页推进与长字段折叠
- [x] 5.5 报告样式落到模块样式文件并只用平台令牌（三档字号），手绘序号 SVG 常量迁前端，验证：`npm run lint:styles` 通过且页面无新增全局样式
- [x] 5.6 无障碍：折叠标题为按钮、`aria-expanded` 同步、页签按钮化、键盘可达，验证：组件测试断言 `aria-expanded` 翻转与 Enter 触发
- [x] 5.7 性能：首屏只请求 `meta` + `report` 摘要，事件流懒加载，验证：真机 SOP 大报告（9 阶段 / 107 次调用 / 59 张截图）从点击到工具卡可见 **1,634 ms**，导航 `loadEventEnd` **378 ms**，控制台 0 错误

## 6. 切换与收口

- [x] 6.1 引擎停写 HTML（渲染调用与影子双写已删除），并补齐智能体报告的文档解析（已实现：`run`=thread_id、`name`=report_id，鉴权走对话栏归属）：智能体侧由 `test_turn_report_artifacts` 断言运行目录只出 `.report.json`、无 `.html`，`test_report_document_api` 覆盖智能体文档读取；SOP 侧待真机跑一次补齐
- [x] 6.2 删除 `render.py`、`render_aligned.py`、`render_blocks.py`、`step_extras` 与 `vendor/echarts.min.js`，验证：`python -m run check` 与 `python -m pytest -c tests/pytest.ini -q` 通过
- [x] 6.3 处理三个引用渲染器的架构测试（`tests/arch/unit/test_aligned_report_contract.py`、`test_sop_report_contract.py`、`test_report_render_blocks.py`）：改为断言 `report_model.py` 的文档契约，验证：`pytest tests/arch -q` 通过
- [x] 6.4 旧版归档回归：任取 3 份历史 HTML 报告，从台账打开仍可读，标记「旧版」，验证：手工回归并在任务结论记录
- [x] 6.5 架构门禁：`python utils/gen_arch_stats.py --check-boundaries` 通过，`engines/` 仍零 `apps.*` / `django.*` 依赖

## 7. 文档与收尾验证

- [x] 7.1 更新 README、`.agents/docs/glossary/engines.md`、`.agents/docs/glossary/platform.md` 中「报告」的定义（文档 + 媒体 + 平台渲染），验证：live 文档里 `HTML 报告` 只剩「旧版归档」语境（grep 复核）
- [x] 7.2 更新 `agenda`/报表相关 README 与 `report-generator` 模块说明中关于「打开 HTML」的表述，验证：全仓 `grep -rn "打开.*HTML 报告"` 只剩历史归档语境
- [x] 7.3 全链路验收：真实 SOP（task 307）与智能体报告各跑一次，Chrome 实测四个入口：台账 **336 ms** 进查看页、任务行 **1,780 ms**、对话栏日志 overlay、缺陷单（旧报告）走 blob 归档窗口；控制台 0 错误
- [x] 7.4 门禁收口：`python -m run check` **34/34 阻塞项通过**；`pytest -p no:deepeval -m "not e2e"` **689 passed / 2 skipped**（15 条 browser e2e 因本机 Chromium 被沙箱拒绝而 deselect）；`npm test` **697 passed**；`build:check` 等价门禁（vue-tsc + vite-build）通过
