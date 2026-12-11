## ADDED Requirements

### Requirement: 报告页头只放标题与编排标签

报告详情页的页头 MUST 只承载：图标、用例标题、编排标签。MUST NOT 在页头放返回 / 导航 / 提交 / 导出类动作按钮；从列表进入的详情页，返回按钮 MUST 放在内容区首行并与内容左边界对齐、右对齐排布。

用例标题 MUST 取报告文档 `meta.case.case_label`，缺失时依次回退 `meta.case.task_title`、`meta.meta.title`。编排标签 MUST 由 `meta.case.orchestration` 映射（`sop`→SOP、`goal`→目标、`team`→团队），为空时 MUST NOT 渲染空标签。

通用约束写在 `.agents/rules/frontend/layout.md`：页头不是工具栏。

#### Scenario: 打开 SOP 报告

- **WHEN** 用户打开一份 SOP 执行的报告
- **THEN** 页头标题显示用例名（如「H6810 定时功能测试（UI 验证）」），右侧跟一个 `SOP` 标签
- **AND** 页头没有「返回报告列表」按钮，该按钮在内容区首行右侧

#### Scenario: 旧报告没有用例信息

- **WHEN** 报告的 `meta` 里没有 `case` 段
- **THEN** 标题回退到 `meta.title` 或 `meta.task`
- **AND** 不渲染编排标签，页面不报错

### Requirement: 报告顶部指标用卡片呈现

报告顶部的结论、耗时、工具、失败、截图、Token MUST 用平台 KPI 卡片（`KpiCard`，`skin="flat"`）呈现，每项一张，MUST 用形状与语义色区分，MUST NOT 用一排无装饰的灰底小格子。

卡片 MUST 等宽排布，宽屏一行六张，窄屏自动折行且 MUST NOT 横向溢出。卡片内部字体 MUST 沿用 BUG 概览那套（手写体标题 + 卡片数字体），MUST NOT 为报告页另起一套。

#### Scenario: 六项指标

- **WHEN** 用户打开一份报告
- **THEN** 顶部是六张 KPI 卡片：结论、耗时、工具、失败、截图、Token
- **AND** 每张卡片有图形标记与自己的语义色

### Requirement: 报告页字体与字号口径

报告页（含报告树、截图墙、截图详情）的字体 MUST 全部是鸿蒙（`--app-font-sans`），MUST NOT 使用等宽字体、手写体或品牌字体——唯一例外是 KPI 卡片内部沿用的 BUG 卡片字体。

字号 MUST 分三档：标题 18、正文 16、标签 14。字重 MUST 只有标题加粗，正文与标签 MUST 保持常规粗细。

#### Scenario: 核对字号

- **WHEN** 开发者检查报告页的文本样式
- **THEN** 标题为 18 且加粗
- **AND** 正文为 16、标签为 14，且都不加粗
- **AND** 除 KPI 卡片外没有非鸿蒙字体

## MODIFIED Requirements

### Requirement: 文档接口分段返回且只读

`GET /api/reports/{run}/{name}/document/?part=` MUST 支持 `meta` / `report` / `trace` / `events` / `raw` 分段，未知分段 MUST 返回 400。`meta` 分段 MUST 给出版本、结论、汇总、验收事项、媒体目录、事件摘要与各分段可用性。

`meta` 分段 MUST 额外给出 `case` 段：用例名（`case_label`）、任务标题（`task_title`）、编排（`orchestration`）、执行类型（`workflow_kind`）与设备（`device`），缺失时字段为空字符串。报告对当前用户不可见时 MUST 返回 404 且不暴露任何字段。

#### Scenario: 首屏只取 meta

- **WHEN** 前端打开报告查看页
- **THEN** 只请求 `part=meta` 并把结论、汇总与验收事项渲染到首屏
- **AND** `meta.case` 一并返回，供页头显示用例名与编排标签

#### Scenario: 事件流分页

- **WHEN** 前端请求 `events` 分段并给出 `cursor`
- **THEN** 只返回该游标之后的一页事件与下一页游标

#### Scenario: 越权定位被拒绝

- **WHEN** 用户请求他人任务的报告文档，或 `name` 含 `../`
- **THEN** 响应为 404
- **AND** 不返回任何文档内容
