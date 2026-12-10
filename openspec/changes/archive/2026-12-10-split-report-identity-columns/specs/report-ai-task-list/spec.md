## MODIFIED Requirements

### Requirement: Report row opens the generated report

只有「查看报告」按钮 MUST 打开该份报告；点击行内其它区域 MUST NOT 跳转或打开报告。打开方式由该行 `view_kind` 决定：`document` 行 MUST 在 `/reports` 内以 `run`、`name` 查询参数打开报告视图（MUST NOT 新增详情路由），数据经报告文档接口分段读取；`legacy_html` 行 MUST 沿用既有读取通道以只读方式打开归档 HTML（SOP 报告走 `GET /api/ai/agent-reports/{run}/{name}/`，智能体报告走对话栏日志的一次性 ticket 通道）。

系统 MUST NOT 把磁盘绝对路径返回前端。报告文件或文档已不存在时 MUST 给出可读错误提示，MUST NOT 让页面进入错误态或崩溃。

#### Scenario: 打开 SOP 报告

- **WHEN** 用户点击一行 `view_kind` 为 `document` 的 SOP 报告的「查看报告」按钮
- **THEN** 前端在 `/reports` 内以查询参数打开该报告
- **AND** 不新增路由、不新开标签页

#### Scenario: 打开智能体报告

- **WHEN** 用户点击一行 `view_kind` 为 `legacy_html` 的智能体报告的「查看报告」按钮
- **THEN** 先换取一次性 ticket，再在浏览器展示该轮归档 HTML

#### Scenario: 点击行内其它区域不跳转

- **WHEN** 用户点击报告行的来源、AI助手、用例、关联或生成时间区域
- **THEN** 页面不跳转、不打开报告

#### Scenario: 文件缺失可读提示

- **WHEN** 报告行对应的文档或归档已在磁盘上被删除
- **THEN** 页面提示「报告不存在」，列表与其它行不受影响

### Requirement: 报告工作台单路由约束

测试报告工作台 MUST 只注册列表页 `/reports` 一个路由。报告正文 MUST 在列表页内以查询参数 `/reports?run={run}&name={name}` 打开，MUST NOT 新增独立的报告详情路由。系统 MUST NOT 注册 `/reports/:runId`、`/reports/{run}/{name}`、`/reports/cases/:resultType` 或等价路径；列表行、任务编号与 KPI 卡 MUST NOT 链到这些路径。

#### Scenario: 直接访问已删的报告详情路由

- **WHEN** 用户直接打开 `/reports/143` 或 `/reports/{run}/{name}`
- **THEN** 前端不渲染报告详情页，落到 404 页

#### Scenario: 用例分解路由不可打开

- **WHEN** 用户直接打开 `/reports/cases/pass`
- **THEN** 前端落到 404 页，MUST NOT 渲染用例分解页

#### Scenario: 列表行打开报告文件而非详情路由

- **WHEN** 用户点击测试报告列表中某行的「查看报告」
- **THEN** 前端在 `/reports` 内以 `run`、`name` 查询参数打开报告
- **AND** 路由路径仍是 `/reports`，刷新后仍打开同一份报告

### Requirement: 报告台账列集合不含结果摘要

报告台账 MUST 展示「来源、AI助手、用例、关联、生成时间、操作」六列，MUST NOT 展示「结果摘要」列。

`AI助手` 列 MUST 显示该报告的责任方：SOP 行为工作流名称，智能体行为助手名称（名称为空时回退助手编号）。`用例` 列 MUST 显示用例名称；没有用例名称时 MUST 显示该行的任务编号（SOP 行取任务 ID，智能体行取助手编号）。

除操作列固定宽度外，其余列 MUST 按可用宽度分摊，MUST NOT 出现单列独占剩余宽度造成的大片留白。行内 MUST NOT 再渲染 SOP 通过/失败标识、设备与耗时，也 MUST NOT 再渲染智能体摘要文案。接口响应 MUST 保持不变：删列 MUST NOT 收缩 `GET /api/reports/` 的 `items` 字段。

#### Scenario: 台账不出现结果摘要列

- **WHEN** 登录用户打开 `/reports`
- **THEN** 表头依次为来源、AI助手、用例、关联、生成时间、操作
- **AND** 不出现结果摘要列

#### Scenario: SOP 行与智能体行的两列取值

- **WHEN** 列表同时存在 SOP 报告与智能体报告
- **THEN** SOP 行的 `AI助手` 为工作流名称、`用例` 为用例名称；用例名称为空时 `用例` 显示任务 ID
- **AND** 智能体行的 `AI助手` 为助手名称、`用例` 为助手编号

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/reports/`
- **THEN** `items` 仍返回原有字段（含 `summary`、`device`、`duration`、`status`）
