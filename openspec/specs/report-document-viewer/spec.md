# report-document-viewer Specification

## Purpose

把执行报告从「引擎产出的离线 HTML 文件」改成「引擎产出报告文档、平台内 Vue 渲染」：一份报告对应一份结构化文档（schema `agent-report/1`）与一组按需加载的截图，测试报告工作台在平台内打开、逐层展开、分页签浏览，旧版 HTML 报告作为只读归档保留。

## Requirements

### Requirement: 报告产物是文档而不是 HTML
一次运行 MUST 产出一份报告文档 `*.report.json`（顶层 `schema` 为 `agent-report/1`）与其媒体目录 `*.report.media/`，MUST NOT 再产出 `*.html` 报告。

文档 MUST 至少包含：`meta`（任务、标题、结论、耗时）、`summary`（工具次数、失败数、截图数、token）、`phases`（子目标分组与角色块）、`steps`（每次工具调用的入参、结果、意图、截图引用、耗时）、`spans`（模型与工具的时间轴区间）、`events`（事件流条目）。字段 MUST 可缺省，渲染方 MUST NOT 因缺字段报错。

文档 MUST 自描述版本；渲染方遇到非 `agent-report/1` 的文档 MUST 显示「报告版本不受支持」的可读提示，MUST NOT 白屏或抛错。文档 MUST NOT 内联 base64 截图，只存媒体相对键。

#### Scenario: 一次运行只产文档

- **WHEN** 一次 SOP 或智能体运行正常结束
- **THEN** 运行目录里出现一份 `*.report.json` 与媒体目录
- **AND** 运行目录里不再出现报告 `*.html`

#### Scenario: 未知版本可读降级

- **WHEN** 文档 `schema` 为 `agent-report/999`
- **THEN** 页面显示「报告版本不受支持」
- **AND** 不出现白屏、控制台报错或半截页面

### Requirement: 文档接口分段返回且只读
系统 SHALL 提供 `GET /api/reports/{run}/{name}/document/`，返回标准信封 `{status, data}`。`data` MUST 只包含请求的分段，分段取值为 `meta`、`report`、`trace`、`events`、`raw`，缺省为 `meta`。

`meta` 分段 MUST 给出任务、结论、统计与页签可用性；`report` 分段 MUST 给出子目标、角色块与步骤；`trace` 分段 MUST 给出时间轴区间与调用列表；`events` 分段 MUST 分页返回，支持 `cursor` 与 `limit`，单页上限 MUST 遵守 `platform-load-budget`；`raw` 分段 MUST 给出记录原文入口。

接口 MUST 只读，MUST NOT 写任何业务表，MUST NOT 回读 HTML。请求的 `run` 或 `name` 含路径分隔符、`..`、或不是该用户可见报告时 MUST 返回 404，且 MUST NOT 泄露其它报告是否存在。

#### Scenario: 首屏只取 meta

- **WHEN** 前端打开一份含 8000 条事件的报告
- **THEN** 首屏请求只取 `meta` 分段
- **AND** 响应体不包含事件流全文

#### Scenario: 事件流分页

- **WHEN** 前端请求 `events` 分段并给出 `cursor`
- **THEN** 只返回该游标之后的一页事件与下一页游标
- **AND** 单页条数不超过上限

#### Scenario: 越权定位被拒绝

- **WHEN** 用户请求他人任务的报告文档，或 `name` 含 `../`
- **THEN** 响应为 404
- **AND** 不返回任何文档内容

### Requirement: 截图按需加载并校验归属
系统 SHALL 提供 `GET /api/reports/{run}/{name}/media/{key}/` 返回截图二进制，并 MUST 校验该报告对该用户可见。`key` MUST 只允许媒体目录下的文件名，含分隔符、`..` 或非文件路径时必须拒绝。响应 MUST 带可缓存头，MUST NOT 返回目录列表。

#### Scenario: 截图按需拉取

- **WHEN** 用户展开一张带截图的工具卡
- **THEN** 浏览器向媒体接口请求该截图并显示
- **AND** 文档响应里没有该截图的 base64

#### Scenario: 越出媒体目录被拒绝

- **WHEN** 请求的 `key` 为 `../../run.jsonl`
- **THEN** 响应为 400 或 404
- **AND** 不返回任何记录文件内容

### Requirement: 报告在平台内按六页签渲染
测试报告查看视图 MUST 在平台内渲染，由测试报告工作台通过查询参数 `/reports?run={run}&name={name}` 打开，MUST NOT 新增独立的报告详情路由，MUST NOT 用 iframe 嵌入 HTML，MUST NOT 新开标签页载入离线文件。

页签 MUST 为「报告 / 概览 / 轨迹 / 阶段 / 事件流 / 原始记录」六个：概览只给运行事实、验收事项与工具分布，执行链路（时间轴与调用列表）MUST 放在「轨迹」页签，MUST NOT 与概览混排。

页签 MUST 复用平台设计令牌与既有 doodle 组件；页面 MUST NOT 引入独立的全局样式表或第二个字体加载入口。

#### Scenario: 平台内打开报告

- **WHEN** 用户从测试报告工作台点开一行新报告
- **THEN** 路由仍为 `/reports`，只带 `run` 与 `name` 查询参数，报告覆盖在工作台之上
- **AND** 页签依次为报告、概览、轨迹、阶段、事件流、原始记录

#### Scenario: 概览与轨迹各司其职

- **WHEN** 用户切到「概览」
- **THEN** 只看到运行事实、验收事项与工具分布，不出现时间轴
- **AND** 切到「轨迹」后才出现时间轴与调用列表

#### Scenario: 刷新与分享同一地址

- **WHEN** 用户刷新该地址，或把地址发给另一位有权查看的同事
- **THEN** 两人都能直接打开同一份报告

### Requirement: 报告区三层分区可折叠且默认收起
报告区 MUST 分三层：子目标分组、角色块（执行者 / 验收者）、工具卡。三层 MUST 各自独立折叠，折叠一层 MUST NOT 改变同层其它分区与上下层的展开状态。首次打开 MUST 三层全部收起，MUST NOT 默认平铺工具卡正文。

收起后每层标题行 MUST 保留辨识信息：子目标分组显示分组名与调用次数；角色块显示角色名；工具卡显示序号、工具名与该次调用耗时。

#### Scenario: 首次打开长报告

- **WHEN** 用户打开一份含 66 次工具调用的报告且未做任何点击
- **THEN** 只显示子目标标题行与调用次数
- **AND** 分组内的角色块、工具卡与截图都不显示

#### Scenario: 逐层展开

- **WHEN** 用户依次点击子目标标题、角色块标题、工具卡标题
- **THEN** 每点击一次只展开该层正文，其余分区保持原状态
- **AND** 工具卡展开后显示意图、入参、结果与截图

### Requirement: 报告区子目标带手绘序号
每个子目标分组 MUST 在标题前显示两位数字序号（`01` 递增，上限 `99`）。序号 MUST 用内联 SVG 描边绘制，MUST NOT 依赖字体字形或位图；颜色 MUST 左红右蓝，并 MUST 呈手绘质感。同一份报告里所有序号 MUST 复用同一份渐变与滤镜定义。

#### Scenario: 五个子目标依次编号

- **WHEN** 报告里有 5 个子目标分组
- **THEN** 标题前依次显示 `01` 到 `05`
- **AND** 每个序号的可读标签为「第 N 个子目标」

#### Scenario: 超过 99 个不出现三位数

- **WHEN** 报告里有 100 个子目标分组
- **THEN** 第 99 与第 100 个都显示 `99`
- **AND** 页面上不出现三位数序号

### Requirement: 折叠与页签对辅助技术可识别
可折叠标题 MUST 是可聚焦的按钮，MUST 通过 `aria-expanded` 反映展开状态并随点击同步翻转；MUST 支持键盘触发。展开指示 MUST 在收起与展开两态可辨。

页签 MUST 用按钮实现并给出当前选中态；切换页签 MUST NOT 改变报告正文数据。

#### Scenario: 键盘展开分组

- **WHEN** 用户用 Tab 聚焦某子目标标题并按 Enter
- **THEN** 该分组展开，`aria-expanded` 变为 `true`
- **AND** 箭头从「收起」变为「展开」

### Requirement: 报告页提供完整执行链路视图
报告页 MUST 提供本次运行的时间轴与调用列表：时间轴 MUST 按模型与工具两条泳道给出每次调用的起止位置，调用列表 MUST 给出每次调用的名称、轮次、耗时并可打开详情。详情 MUST 分「概述 / 参数 / 结果」三个页签，呈现该次调用的阶段、轮次、耗时、状态、意图、入参与结果。

截图 MUST 可点击放大，放大层 MUST 覆盖在内容之上且可关闭。

#### Scenario: 从条形打开详情

- **WHEN** 用户点击时间轴上的某个工具条形
- **THEN** 抽屉打开并显示该次调用的四个页签
- **AND** 抽屉标题为工具名与该次耗时

#### Scenario: 放大截图

- **WHEN** 用户点击工具卡里的截图
- **THEN** 大图浮层覆盖在页面之上
- **AND** 点击浮层可关闭并回到原位置

### Requirement: 事件流与原始记录可读且完整
事件流 MUST 逐条给出时刻、类型与字段，按类型着色，长字段 MUST 折叠后展开看全文。原始记录 MUST 给出报告文档与记录原文的定位，MUST NOT 把全文一次性塞进首屏。

#### Scenario: 长字段折叠

- **WHEN** 一条事件字段超过一屏
- **THEN** 该字段默认折叠，只显示字段名
- **AND** 展开后可见全文

### Requirement: 旧版 HTML 报告只读归档
列表行 MUST 用 `view_kind` 区分 `document`（新文档）与 `legacy_html`（旧版归档）。`legacy_html` 行 MUST 标注「旧版」，点击 MUST 走原有的一次性 ticket / 内容接口以 blob 形式打开，MUST NOT 渲染成平台内报告页。

系统 MUST NOT 把旧 HTML 反解成文档，MUST NOT 为旧行伪造文档接口结果。

#### Scenario: 旧版行仍可查看

- **WHEN** 用户点击一行 `view_kind` 为 `legacy_html` 的报告
- **THEN** 浏览器以只读方式打开该份旧 HTML
- **AND** 列表上该行带「旧版」标记

#### Scenario: 旧版行不进入新渲染页

- **WHEN** 用户打开 `/reports?run={run}&name={name}` 且该报告只有旧 HTML
- **THEN** 页面提示「该报告为旧版，只能以归档方式查看」
- **AND** 提供打开归档的入口

### Requirement: 报告文档的唯一数据源是回复的官方内容块
报告文档 MUST 从记录本身派生：回复内容取官方内容块，用量与耗时取记录中的事件，MUST NOT 从模型自由文本里猜结构，MUST NOT 让页面二次调用模型补全。

#### Scenario: 用量取自记录

- **WHEN** 某轮模型调用记录了输入、输出、缓存命中与缓存写入 token
- **THEN** 报告的用量与该记录一致
- **AND** 页面上不出现页面侧估算的数字

### Requirement: 报告正文的 Markdown 与 JSON 由平台渲染
回复正文中的 Markdown MUST 渲染为平台样式（标题、列表、表格、代码高亮），JSON MUST 以高亮缩进结构渲染，超长 JSON MUST 折叠。渲染 MUST 在平台内完成，MUST NOT 依赖引擎预渲染的 HTML 片段。

#### Scenario: JSON 高亮折叠

- **WHEN** 工具结果是一段超过 20 行的 JSON
- **THEN** 页面以高亮缩进结构显示并默认折叠
- **AND** 展开后可见完整结构
