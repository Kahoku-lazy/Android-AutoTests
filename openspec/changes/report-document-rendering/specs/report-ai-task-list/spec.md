## MODIFIED Requirements

### Requirement: Report list is sourced from generated reports

`GET /api/reports` MUST 返回标准信封 `{status, data}`，`data` 含 `summary`、`total`、`items`。`items` 的每一行 MUST 对应一份**已生成的报告**：新报告对应一份报告文档（`view_kind` 为 `document`，落盘为 `*.report.json`），旧报告对应一份归档 HTML（`view_kind` 为 `legacy_html`），按报告生成时间倒序。列表 MUST 只读，MUST NOT 写任何业务表，MUST NOT 扫描磁盘目录来发现报告。可见性 MUST 与任务清单模块一致。扫描与返回上限 MUST 遵守 `platform-load-budget` 的既有约束。

#### Scenario: 列表一行对应一份报告

- **WHEN** 登录用户请求 `GET /api/reports/`
- **THEN** `items` 的每行携带来源标记、查看定位与 `view_kind`
- **AND** 一行对应一份已生成的报告

#### Scenario: 空结果

- **WHEN** 当前用户没有任何已生成报告
- **THEN** `items` 为空列表，`total` 为 0

#### Scenario: 新旧报告同列可见

- **WHEN** 台账里同时有文档报告与归档 HTML 报告
- **THEN** 两类行都出现在 `items` 里
- **AND** 每行 `view_kind` 与它的落盘形态一致

### Requirement: Only completed runs produce report rows

报告行 MUST 来自两条且仅两条来源：

1. **SOP 报告**（`source` 为 `sop`）：终态任务（`completed`/`success`/`failed`）且结果里带报告定位（`report_run` 与 `report_name` 均非空），对应 `logs/agents/backend_bridge/` 下的报告文档；定位指向 `*.html` 的旧记录 MUST 以 `legacy_html` 入列。
2. **智能体报告**（`source` 为 `agent`）：正常完成的助手对话轮次（助手消息带非空 `report_id`），对应 `logs/agents/assistants/` 下的报告文档；旧记录 MUST 以 `legacy_html` 入列。

`failed` 既包含验收不通过，也包含运行中异常中断；两者只要结果里带报告定位，MUST 同等入列。

未执行（`pending`）、执行中（`running`）、取消（`cancelled`）与中断（`interrupted`）的任务/轮次 MUST NOT 出现在 `items`。

#### Scenario: 完成的 SOP 任务进入列表

- **WHEN** 一条任务正常跑完（完成或失败），结果里带报告定位
- **THEN** `items` 含一行 `source` 为 `sop` 的报告，携带该定位
- **AND** 新运行的该行 `view_kind` 为 `document`

#### Scenario: 异常中断的失败任务与验收不通过同等入列

- **WHEN** 一条任务在运行中因模型调用异常中断进入 `failed`，结果里带报告定位
- **THEN** `items` 含一行 `source` 为 `sop` 的报告，与验收不通过产生的报告没有差别对待

#### Scenario: 完成的助手轮次进入列表

- **WHEN** 平台助手某对话栏的一轮正常完成，消息上登记了 `report_id`
- **THEN** `items` 含一行 `source` 为 `agent` 的报告

#### Scenario: 未执行与执行中不进入列表

- **WHEN** 存在 `pending` 或 `running` 的任务，或某对话栏仍有一轮在运行
- **THEN** `items` 不含这些任务/轮次的任何行，`summary` 也不计入它们

#### Scenario: 取消与中断不进入列表

- **WHEN** 一条任务被用户关闭（`cancelled`）或因重启/预算中断（`interrupted`）
- **THEN** `items` 不含该任务的行

#### Scenario: 历史 HTML 定位以旧版入列

- **WHEN** 某条历史任务的报告定位指向 `*.html`
- **THEN** 该行 `view_kind` 为 `legacy_html`
- **AND** 该行不因缺少报告文档而从列表消失

### Requirement: Report row opens the generated report

点击报告行（或其「查看报告」操作）MUST 打开该份报告，打开方式由该行 `view_kind` 决定：`document` 行 MUST 在平台内进入报告查看页 `/reports/{run}/{name}`，数据经报告文档接口分段读取；`legacy_html` 行 MUST 沿用既有读取通道以只读方式打开归档 HTML（SOP 报告走 `GET /api/ai/agent-reports/{run}/{name}/`，智能体报告走对话栏日志的一次性 ticket 通道）。

系统 MUST NOT 把磁盘绝对路径返回前端。报告文件或文档已不存在时 MUST 给出可读错误提示，MUST NOT 让页面进入错误态或崩溃。

#### Scenario: 打开 SOP 报告

- **WHEN** 用户点击一行 `view_kind` 为 `document` 的 SOP 报告
- **THEN** 前端进入 `/reports/{run}/{name}` 并在平台内渲染该报告
- **AND** 不新开标签页

#### Scenario: 打开智能体报告

- **WHEN** 用户点击一行 `view_kind` 为 `legacy_html` 的智能体报告
- **THEN** 先换取一次性 ticket，再在浏览器展示该轮归档 HTML

#### Scenario: 文件缺失可读提示

- **WHEN** 报告行对应的文档或归档已在磁盘上被删除
- **THEN** 页面提示「报告不存在」，列表与其它行不受影响

### Requirement: 报告台账接口返回标准信封

`/api/reports/` MUST 返回标准信封 `{status, data}`，业务负载放在 `data` 中且 MUST NOT 自带 `status` 字段，`data` 含 `summary`、`total`、`items`。报告正文读取 MUST 由报告文档接口承担，清单接口 MUST NOT 内联报告正文。

系统 MUST NOT 提供 `/api/reports/cases/`、`/api/reports/run/{run_id}/`、`/api/reports/{filename}/` 与 `/api/reports/{filename}/content/`；直接访问这些路径 MUST 返回 404。旧版归档的文件内容接口 MUST 只服务 `legacy_html` 行，MUST NOT 服务新报告。

#### Scenario: 报告列表使用信封

- **WHEN** 登录用户请求 `GET /api/reports/`
- **THEN** 响应为 200 且顶层只有 `status` 与 `data`
- **AND** `data` 含 `summary`、`total`、`items`
- **AND** `items` 的每行不带报告正文

#### Scenario: 用例分解与 Run 详情端点不存在

- **WHEN** 请求 `GET /api/reports/cases/` 或 `GET /api/reports/run/{run_id}/`
- **THEN** 响应为 404，MUST NOT 返回信封或任何报告负载

#### Scenario: 旧文件端点已退役

- **WHEN** 请求 `GET /api/reports/{filename}/` 或 `GET /api/reports/{filename}/content/`
- **THEN** 响应为 404

#### Scenario: 新文档接口存在

- **WHEN** 请求 `GET /api/reports/{run}/{name}/document/?part=meta`
- **THEN** 响应为 200 且返回标准信封
- **AND** `data` 只含 `meta` 分段

## REMOVED Requirements

### Requirement: 报告工作台单路由约束

**Reason**: 报告改为平台内渲染后必须有一个可刷新、可分享的查看页；单路由约束与报告形态冲突。

**Migration**: 由下方 ADDED 的「报告工作台两路由约束」替代：列表页 `/reports` 与查看页 `/reports/{run}/{name}`；用例分解路径仍然禁止。

## ADDED Requirements

### Requirement: 报告工作台两路由约束

测试报告工作台 MUST 注册列表页 `/reports` 与报告查看页 `/reports/{run}/{name}` 两个路由。系统 MUST NOT 注册 `/reports/cases/:resultType` 或等价的用例分解路径；列表行、任务编号与 KPI 卡 MUST NOT 链到这些路径。报告查看页 MUST 只由列表行与任务/缺陷单的报告入口进入，MUST NOT 在页内再嵌一层报告列表。

#### Scenario: 报告查看页可直达

- **WHEN** 用户直接打开 `/reports/20261203_183000/20261203_183000_sop_bound`
- **THEN** 前端渲染该份报告
- **AND** 刷新后仍渲染同一份

#### Scenario: 用例分解路由不可打开

- **WHEN** 用户直接打开 `/reports/cases/pass`
- **THEN** 前端落到 404 页，MUST NOT 渲染用例分解页

#### Scenario: 列表行进入查看页

- **WHEN** 用户点击测试报告列表中的一行新报告
- **THEN** 前端进入 `/reports/{run}/{name}` 并渲染报告
