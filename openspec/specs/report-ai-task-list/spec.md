# report-ai-task-list Specification

## Purpose

把测试报告工作台接到「已生成的报告」：SOP 报告来自带定位的终态任务，智能体报告来自正常完成的助手对话轮次。台账统计报告数量，行按来源携带用例名称与任务 ID 或助手编号与名称；点击一行打开该份 HTML 报告。

## Requirements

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

### Requirement: Report summary counts reports

`summary` MUST 统计**报告数量**：`total_reports`（报告总数）、`sop_reports`（SOP 报告数）、`agent_reports`（智能体报告数），且 `total_reports` MUST 等于 `sop_reports` 与 `agent_reports` 之和。系统 MUST NOT 再返回任务通过率、通过/失败计数或每日趋势负载。

#### Scenario: 混合来源计数

- **WHEN** 当前查询命中 3 份 SOP 报告与 2 份智能体报告
- **THEN** `summary` 为 `total_reports` 5、`sop_reports` 3、`agent_reports` 2

#### Scenario: 空结果计数为零

- **WHEN** 当前用户没有任何已生成报告
- **THEN** `summary` 三项均为 0

### Requirement: SOP report rows carry case identity and task id

`source` 为 `sop` 的行 MUST 携带：`report_run`、`report_name`（查看定位）、`task_id`（关联任务 ID）、`task_title`、`case_label`（用例名称）、设备展示名、任务终态、`verdict`（结论，取值为 `pass` / `fail`）、起止时间与耗时文案。`case_label` MUST 只由任务冻结的用例身份算出，口径与任务清单、BUG 单一致：一条用例显示标题；多条显示「第一条标题 · 共 N 条」；里程碑来源显示「里程碑」；没有用例身份显示空串。系统 MUST NOT 回读用例库，也 MUST NOT 从步骤名或附件正文反推用例名。

`verdict` MUST 由该任务的结果派生，MUST NOT 通过读取磁盘上的报告文档得到；任务终态为完成时 MUST 为 `pass`，为失败时 MUST 为 `fail`。`verdict` 与同一份报告文档的结论 MUST 一致。

#### Scenario: 单用例报告行

- **WHEN** 报告对应任务的冻结身份只含一条用例
- **THEN** 该行 `case_label` 为该用例标题，`task_id` 为任务编号

#### Scenario: 多用例与里程碑

- **WHEN** 冻结身份含多条用例，或来源为里程碑
- **THEN** `case_label` 分别为「第一条标题 · 共 N 条」或「里程碑」

#### Scenario: 无用例身份

- **WHEN** 任务没有冻结用例身份（旧任务或里程碑外无行）
- **THEN** `case_label` 为空串，页面显示「—」，不编造用例名

#### Scenario: 行结论与任务终态一致

- **WHEN** 一条 SOP 任务因验收驳回进入失败终态
- **THEN** 该行 `verdict` 为 `fail`
- **AND** 它对应的报告文档结论也是 FAIL

### Requirement: Agent report rows carry assistant identity

`source` 为 `agent` 的行 MUST 携带：`assistant_id`（助手编号）、`assistant_name`（助手显示名）、`thread_id`、`report_id`（查看定位）、`summary`（该轮一句话结果）与 `created_at`。助手名片已删除时，`assistant_id` MUST 仍显示，`assistant_name` MUST 回落为空串，MUST NOT 因此隐藏该行或报错。

#### Scenario: 智能体报告行带编号与名称

- **WHEN** 某轮报告对应助手名片存在
- **THEN** 该行同时显示助手编号与显示名

#### Scenario: 名片删除后报告仍可查

- **WHEN** 报告对应助手名片已被删除
- **THEN** 该行仍出现在列表，编号照常显示，名称为空

### Requirement: Report workbench filters by source

测试报告工作台 SHALL 提供来源筛选条「全部 / SOP / 智能体」，每项显示当前查询条件下的报告条数，MUST 使用共享 `FilterTabs`。筛选条 SHALL 辅以关键字（匹配用例名称、任务 ID、助手名称或助手编号）与日期区间过滤。切换筛选 MUST 只改变同一张报告表的行，MUST NOT 为每个来源各渲染一张表，MUST NOT 产生页签内层纵向滚动。

#### Scenario: 计数跟随当前查询

- **WHEN** 当前查询命中 5 份报告（3 SOP、2 智能体）
- **THEN** 筛选条依次显示「全部 5」「SOP 3」「智能体 2」

#### Scenario: 切换来源复用同一张表

- **WHEN** 用户从「全部」切到「智能体」
- **THEN** 页面只有一张报告表，表内只剩智能体报告行

#### Scenario: 关键字命中任务 ID

- **WHEN** 用户在关键字框输入某 SOP 报告的任务编号
- **THEN** 列表只剩该任务对应的报告行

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

### Requirement: Empty copy points to task execution

`items` 为空时，工作台 MUST 提示「报告在执行完成后生成」，并引导用户去任务清单或平台助手发起执行。文案 MUST NOT 引导用户去「执行引擎」跑测试。

#### Scenario: 空表提示

- **WHEN** 报告表没有任何行
- **THEN** 空态说明报告在执行完成后生成，并提到任务清单或平台助手，不提执行引擎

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

### Requirement: 报告工作台两路由约束

测试报告工作台 MUST 只注册两个路由：列表页 `/reports` 与报告查看页 `/reports/{run}/{name}`（`run`、`name` 为路径参数）。报告正文 MUST 由查看页路由承载，MUST NOT 再以查询参数在列表页内展开。系统 MUST NOT 注册 `/reports/:runId` 单参数详情路由、`/reports/cases/:resultType` 或用例分解等价路径；列表行、任务编号与 KPI 卡 MUST NOT 链到这些路径。

#### Scenario: 详情路由可直达

- **WHEN** 用户直接打开 `/reports/{run}/{name}`
- **THEN** 前端渲染该份报告
- **AND** 不先落到列表页

#### Scenario: 单参数详情路由不可打开

- **WHEN** 用户直接打开 `/reports/143`
- **THEN** 前端落到 404 页，MUST NOT 把 `143` 当作报告运行目录渲染

#### Scenario: 用例分解路由不可打开

- **WHEN** 用户直接打开 `/reports/cases/pass`
- **THEN** 前端落到 404 页，MUST NOT 渲染用例分解页

#### Scenario: 列表行进入详情路由

- **WHEN** 用户点击测试报告列表中某行的「查看报告」
- **THEN** 前端进入 `/reports/{run}/{name}`
- **AND** 刷新后仍打开同一份报告

### Requirement: 报告行展示任务种类

`source` 为 `sop` 的报告行 MUST 额外展示该任务冻结的种类。UI 自动化行 MUST 继续展示设备与用例名称。用例编写行没有设备时，设备字段 MUST 为空。需求拆解行 MUST 展示模块数量，设备与用例名称 MUST 为空，并且 MUST NOT 因此从列表中隐藏。筛选来源时，这三种任务报告仍同属 SOP 来源，MUST NOT 另开报告来源。

#### Scenario: 拆解报告不要求设备

- **WHEN** 一份需求拆解报告进入报告清单
- **THEN** 该行显示种类「需求拆解」和模块数量
- **AND** 设备与用例名称显示为「—」

#### Scenario: 三种任务报告共用 SOP 筛选

- **WHEN** 用户把报告来源筛选为「SOP」
- **THEN** UI 自动化、用例编写和需求拆解的报告都出现
- **AND** 智能体报告不出现

### Requirement: 报告台账列集合不含结果摘要

报告台账 MUST 展示「来源、结论、AI助手、用例、关联、生成时间、操作」七列，MUST NOT 展示「结果摘要」列。台账首列 MUST 是行勾选框，用于批量删除；该勾选列 MUST NOT 计入上述七列数据列。

`结论` 列 MUST 是该行唯一的通过/失败呈现位置：SOP 行显示 `PASS` / `FAIL` 短标记并按结论取语义色，智能体行 MUST 显示「—」；行内其它列 MUST NOT 再渲染通过/失败标识、设备与耗时，也 MUST NOT 再渲染智能体摘要文案。`结果摘要`（长文案）MUST NOT 恢复。

`AI助手` 列 MUST 显示该报告的责任方：SOP 行为工作流名称，智能体行为助手名称（名称为空时回退助手编号）。`用例` 列 MUST 显示用例名称；没有用例名称时 MUST 显示该行的任务编号（SOP 行取任务 ID，智能体行取助手编号）。

除操作列固定宽度外，其余列 MUST 按可用宽度分摊，MUST NOT 出现单列独占剩余宽度造成的大片留白。接口响应 MUST 保持不变：改列 MUST NOT 收缩 `GET /api/reports/` 的 `items` 字段，新增的 `verdict` 为增量字段。

#### Scenario: 台账不出现结果摘要列

- **WHEN** 登录用户打开 `/reports`
- **THEN** 表头依次为勾选、来源、结论、AI助手、用例、关联、生成时间、操作
- **AND** 不出现结果摘要列

#### Scenario: SOP 行与智能体行的两列取值

- **WHEN** 列表同时存在 SOP 报告与智能体报告
- **THEN** SOP 行的 `AI助手` 为工作流名称、`用例` 为用例名称；用例名称为空时 `用例` 显示任务 ID
- **AND** 智能体行的 `AI助手` 为助手名称、`用例` 为助手编号、`结论` 显示「—」

#### Scenario: 结论列按语义色区分

- **WHEN** 台账里同时有 PASS 与 FAIL 的 SOP 行
- **THEN** 两种标记使用不同的语义色
- **AND** 标记文字仍可读，不依赖颜色单独表达结论

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/reports/`
- **THEN** `items` 仍返回原有字段（含 `summary`、`device`、`duration`、`status`）
- **AND** 额外返回 `verdict`

### Requirement: 报告台账支持勾选批量删除与清空

报告台账 MUST 提供行勾选（首列复选框，支持全选当前页），并 MUST 提供 `删除所选（N）` 与 `调试 · 清空` 两个动作。`删除所选` 在未勾选时 MUST 禁用；`调试 · 清空` 在台账为空时 MUST 禁用。两个动作 MUST 先弹二次确认，确认文案 MUST 说明删除不可恢复且包含截图与事件记录。

确认后前端 MUST 用一次请求提交全部所选行（SOP 行带 `run` 与 `name`，智能体行带 `thread_id` 与 `report_id`）。成功返回后 MUST 清空勾选、重新拉取台账，并 MUST 让页码回到有效范围。响应里 `failed` 大于 0 时 MUST 提示成功与失败条数。

删除失败 MUST 只提示错误，MUST NOT 清空勾选，便于重试。

#### Scenario: 勾选两行删除

- **WHEN** 用户勾选两行报告并点「删除所选（2）」后确认
- **THEN** 两行从台账消失，概览的报告总数减 2
- **AND** 勾选状态清空

#### Scenario: 未勾选时禁用

- **WHEN** 台账有行但未勾选任何行
- **THEN** `删除所选（0）` 处于禁用态

#### Scenario: 清空台账

- **WHEN** 用户点「调试 · 清空」并确认
- **THEN** 台账显示空态，概览计数归零
- **AND** 页面停在有效的第一页

#### Scenario: 取消确认不删除

- **WHEN** 用户在二次确认弹窗里点取消
- **THEN** 不发起删除请求
- **AND** 勾选与列表保持原样
