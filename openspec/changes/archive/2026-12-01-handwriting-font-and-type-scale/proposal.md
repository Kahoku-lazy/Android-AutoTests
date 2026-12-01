## Why

平台默认字体换成手写体栈（拉丁 `乐米小奶泡体` + 中文 `乐米拾光手札体`）之后，原来按鸿蒙黑体定的 12px / 14px 两档不再适用：手写体的 x-height 与字宽都更小，12px 的标签发糊、14px 的正文在 1440 宽下读起来偏小。需求方据此指定新的排版口径——**正文 20 加粗、标题 24 加粗、状态与注释小标签 16 加粗**——并明确「鸿蒙黑体的资产与取用策略保留，只退成回退」。

同时，主规格里仍写死着旧口径（`14px` 正文、`12px` 小标签、`字号 7 档…MUST NOT 改变`、`/tasks` 试点 `MUST 保持 font-synthesis: none`），与代码现状冲突。本变更把实现口径与规格口径一次性对齐，避免后续按规格改代码时把字号又改回 14 / 12。

## What Changes

- **BREAKING**（视觉层）：`--font-body` 首选族由 `HarmonyOS Sans SC` 换成手写体栈（`TaskPilotNaipao` → `TaskPilotChinese`），鸿蒙退到回退链第一位；字体文件、官方 TTF、`@font-face`、`python -m utils.fetch_fonts` 取用策略与「缺失不阻断构建」全部保留。
- 字号刻度改为三档：`--font-size-sm` 14→20（正文，`body` 同步 700）、`--font-size-xs` 12→16（状态 / 注释 / 小标签 / 表头）；`md` 16、`lg` 20、`xl` 24、`2xl` 32、`42`、`3xl` 48 值不变。
- Element Plus 六档字号映射随之重排为 `xl / lg / sm / sm / xs / xs`（24 / 20 / 20 / 20 / 16 / 16），保持单调。
- 字重口径统一：手写体只有 400 真字重，全局 `body { font-synthesis: weight }`；`/tasks` 试点作用域、卡片根、SketchCard 原有的 `font-synthesis: none` 一并改成 `weight`。
- 表单控件补 `font-family: inherit`（`.el-input__inner` / `.el-textarea__inner` / `.el-range-input`），否则浏览器给输入框兜底 Arial，与手写体混排。
- `/tasks` 的 `task-font-pilot` 作用域保留为历史标记，但退化为 no-op（与全局默认同值），不再单独声明 `font-synthesis`。
- 模块规格里写死的字号像素值统一改到新口径（表头 / 次级 16、正文与表格单元格 20、章节标题 20、页面标题 24）。
- 不改：字号以外的刻度（间距、圆角、阴影、动效）、路由、接口、数据；AI 执行报告 HTML 正文仍按 `ae-harness-report-render` 首选鸿蒙，只品牌标题用字酷飞扬。

## 关联文档

无 PRD 编号：本次是需求方直接指定的视觉口径调整（默认字体换代 + 三档字号），需求入口为 2026-12-01 会话结论；可验收的契约即本变更的规格增量。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `frontend-l0-design-tokens`: 移除「全站 UI 字体由鸿蒙承载」，新增「默认 UI 字体为手写体栈，鸿蒙黑体作回退与兜底」与「字号刻度为三档（正文 20 / 标题 24 / 小标签 16）」；字号下限 12→16；Element Plus 映射表重排
- `task-list-module`: `/tasks` 卡字体试点转正为全局默认，作用域退化为 no-op，`font-synthesis` 由 `none` 改 `weight`，字号跟随全局三档
- `bug-ticket-management`: 列表与详情的字号口径由 16 / 14 / 12 改为 16 / 20
- `device-pool-table`: 表格三档字号改为表头 16 / 正文 20 / 时间戳 16
- `serial-log-module`: 列头 16 / 表体 20
- `ops-model-config`: 表头 16 / 正文 20 / 次级 16
- `ops-user-console`: 表头与次级 16 / 正文 20
- `frontend-doodle-kpi-card`: 章节标题 20 / 卡片标题 16 / 其余文本 20
- `frontend-doodle-sketched-ui-kit`: 控件 label 由 14 改 20
- `frontend-l5-overlay`: 错误内容卡正文由 14 改 20

## Impact

- 前端代码：`shared/styles/tokens.css`（字体栈 + 字号 + EP 映射）、`src/style.css`（`body` 字重、输入框继承）、`shared/styles/card-fonts.css` 不变、`shared/styles/cards.css`、`shared/styles/workbench-theme.css`、`shared/components/AppSidebar.style.css`、`shared/components/SketchCard.vue`、`modules/task-list/task-font-pilot.css`、`views/LoginView.vue`（页脚字体文案）
- 规格文档：上述 10 个 capability 的 delta
- 视觉代价：字号抬一档后，`/tasks` 表格出现省略号的单元格由 18 增至 41（用例名、附件名），平台助手卡的角色行出现省略；`/bugs` 搜索框 placeholder 被截断
- 体积与性能：拾光手札 woff2 2.5 MB 在全站首屏取一次（此前侧栏已使该字体全局加载，本次不新增下载）
- 回滚：`--font-body` 首族换回鸿蒙、`--font-size-xs/sm` 改回 12/14、删 `body` 的 `font-weight` 与两处 `font-family: inherit`
