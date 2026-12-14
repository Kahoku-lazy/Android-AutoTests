## MODIFIED Requirements

### Requirement: Report row opens the generated report

只有「查看报告」按钮 MUST 打开该份报告；点击行内其它区域 MUST NOT 跳转或打开报告。打开方式由该行 `view_kind` 决定：`document` 行 MUST 进入 `/reports/{run}/{name}` 在平台内渲染该报告（`run`、`name` 为路径参数），数据经报告文档接口分段读取；`legacy_html` 行 MUST 沿用既有读取通道以只读方式打开归档 HTML（SOP 报告走 `GET /api/reports/{run}/{name}/file/`，智能体报告走对话栏日志的一次性 ticket 通道）。

历史 HTML 报告读取 MUST 校验请求者对相应任务/对话栏的可见性，MUST NOT 只靠登录态放行；`run` 与 `name` MUST 是单段路径（不含分隔符与 `..`），文件 MUST 落在报告根目录内且后缀为 `.html`。不可见与不存在 MUST 返回同一个 404，MUST NOT 通过状态码区分。

系统 MUST NOT 把磁盘绝对路径返回前端。报告文件或文档已不存在时 MUST 给出可读错误提示，MUST NOT 让页面进入错误态或崩溃。

#### Scenario: 打开 SOP 报告

- **WHEN** 用户点击一行 `view_kind` 为 `document` 的 SOP 报告的「查看报告」按钮
- **THEN** 前端进入 `/reports/{run}/{name}` 并在平台内渲染该报告
- **AND** 不新开标签页

#### Scenario: 打开智能体报告

- **WHEN** 用户点击一行 `view_kind` 为 `legacy_html` 的智能体报告的「查看报告」按钮
- **THEN** 先换取一次性 ticket，再在浏览器展示该轮归档 HTML

#### Scenario: 点击行内其它区域不跳转

- **WHEN** 用户点击报告行的来源、AI助手、用例、关联或生成时间区域
- **THEN** 页面不跳转、不打开报告

#### Scenario: 文件缺失可读提示

- **WHEN** 报告行对应的文档或归档已在磁盘上被删除
- **THEN** 页面提示「报告不存在」，列表与其它行不受影响

#### Scenario: 历史报告按作者可见

- **WHEN** 另一位登录用户请求 `GET /api/reports/{run}/{name}/file/`
- **THEN** 响应为 404，且不返回任何报告内容
- **AND** 任务作者请求同一地址得到该份归档 HTML

#### Scenario: 历史报告路径穿越被拒绝

- **WHEN** `run` 或 `name` 含 `..`、路径分隔符，或文件后缀不是 `.html`
- **THEN** 响应为 404，MUST NOT 读到报告根目录之外的文件
