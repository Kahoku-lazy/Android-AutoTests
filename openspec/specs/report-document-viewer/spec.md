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

### Requirement: 截图按需加载并校验归属

系统 SHALL 提供 `GET /api/reports/{run}/{name}/media/{key}/` 返回截图二进制，且 MUST 校验该报告对当前用户可见。`key` MUST 只允许媒体目录下的文件名，含分隔符、`..` 或非文件路径时必须拒绝。响应 MUST 带可缓存头，MUST NOT 返回目录列表。

前端 MUST 只在截图墙的格子进入视口时才请求该截图，MUST NOT 在打开报告时一次性拉取全部截图，MUST NOT 把截图 base64 内联进文档响应。打开详情时 MUST 复用已加载的那张，MUST NOT 重复请求同一 `key`。

#### Scenario: 截图按需拉取

- **WHEN** 用户打开一份含 20 张以上截图的报告且没有滚动
- **THEN** 只有首屏可见格子的截图被请求
- **AND** 向下滚动后新进入视口的格子才请求自己的截图

#### Scenario: 越出媒体目录被拒绝

- **WHEN** 请求的 `key` 为 `../../run.jsonl`
- **THEN** 响应为 400 或 404
- **AND** 不返回任何记录文件内容

### Requirement: 报告区三层分区可折叠且默认收起

报告区 MUST 分三层：子目标分组、角色块（执行者 / 验收者）、工具卡。三层 MUST 各自独立折叠，折叠一层 MUST NOT 改变同层其它分区与上下层的展开状态。首次打开 MUST 三层全部收起，MUST NOT 默认平铺工具卡正文。

收起后每层标题行 MUST 保留辨识信息：子目标分组显示分组名、调用次数与角色数；角色块显示角色名；工具卡显示序号、工具名与该次调用耗时。

#### Scenario: 首次打开长报告

- **WHEN** 用户打开一份含 66 次工具调用的报告且未做任何点击
- **THEN** 只显示子目标标题行（含调用次数与角色数）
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

### Requirement: 事件与原始记录只落盘不在报告页展示

事件记录与原始定位 MUST 继续由引擎落盘、由报告文档接口保留可读（`events` / `raw` 分段），MUST NOT 因前端下线而删除文件、删除接口或改变分段结构。报告页 MUST NOT 再提供「事件流」「原始记录」两个展示页签，MUST NOT 为它们保留空面板或死链。

#### Scenario: 文件与接口仍在

- **WHEN** 报告运行结束后查看运行目录
- **THEN** 记录文件（`*.jsonl`、`*.aligned.json`）仍在
- **AND** `GET /api/reports/{run}/{name}/document/?part=events` 与 `?part=raw` 仍返回数据

#### Scenario: 报告页不再有这两个页签

- **WHEN** 用户打开报告查看页
- **THEN** 页签条上没有「事件流」与「原始记录」
- **AND** 页面上也没有它们的面板或空白占位

### Requirement: 截图页签按子目标与角色组织截图墙

报告查看视图 MUST 提供「截图」页签，位置 MUST 紧跟「报告」。页签内 MUST 分三列：第一列子目标（步骤名）导航，逐项显示两位编号、名称与该步帧数；第二列「执行 / 验收」切换，显示当前子目标下两档各自的帧数；第三列截图墙。

切子目标 MUST 只改第三列内容与第二列计数，MUST NOT 重新请求报告正文；切执行/验收 MUST 只改第三列。首次进入 MUST 选中第一个有执行帧的子目标与「执行」档，MUST NOT 让第三列空着。截图墙 MUST 按可用宽度自适应列数，窄屏 MUST NOT 横向溢出。墙上每格 MUST 只显示截图与一句意图标题，MUST NOT 直接铺开输出与 Think 全文。

报告页签 MUST 保持原有的三层折叠结构（子目标 → 角色 → 工具卡），MUST NOT 被截图页签替换。

#### Scenario: 首次进入截图页签直接看到帧

- **WHEN** 用户切到「截图」页签
- **THEN** 第一列选中第一个子目标、第二列选中「执行」
- **AND** 第三列已经显示该子目标的截图，无需任何点击

#### Scenario: 切子目标只换内容

- **WHEN** 用户在第一列点第二个子目标
- **THEN** 第三列换成该子目标的截图
- **AND** 第二列的执行/验收计数同步该子目标

#### Scenario: 报告页签仍是三层折叠

- **WHEN** 用户在「报告」页签
- **THEN** 仍按子目标 → 角色 → 工具卡逐层展开
- **AND** 不出现截图墙

#### Scenario: 窄屏不横向溢出

- **WHEN** 窗口宽度小于 900px
- **THEN** 截图墙列数降到 2 列以内，页面不出现横向滚动

### Requirement: 截图详情展示意图、输出与思考

点击墙上任一截图 MUST 打开详情：左侧 MUST 是带标注的大图，右侧 MUST 依次给出工具、意图、输出（验收帧为断言原文）与 Think（验收帧为结论）。详情 MUST 支持 Esc、点击遮罩与关闭键三种关闭方式，MUST 声明为模态对话框（`role="dialog"` + `aria-modal`），MUST NOT 用原生 `title` 承载这些信息。

#### Scenario: 点开截图看到动作细节

- **WHEN** 用户点击一张 `adb_tap` 的截图
- **THEN** 详情里显示该帧大图与标注点
- **AND** 显示「输出：点 (x, y)」与当时的 Think 摘要

#### Scenario: 关闭详情

- **WHEN** 用户按 Esc（或点遮罩、点关闭键）
- **THEN** 详情关闭并回到截图墙

#### Scenario: 验收截图详情给断言

- **WHEN** 用户点开一张验收截图
- **THEN** 右侧显示断言原文与结论
- **AND** 截图上没有任何断言框

### Requirement: 报告帧标注点按与滑动

截图 MUST 标出该动作发生的位置：点按类动作 MUST 在归一化坐标处画点；滑动类动作 MUST 画出起点与终点，并用箭头从起点指向终点。标注 MUST 以 SVG 叠加在截图上，MUST NOT 改写截图本身，MUST NOT 依赖额外图片。墙与详情 MUST 都带标注。

截图页签 MUST 提供「标注」开关，关闭后 MUST 隐藏全部标注且不影响截图本身。标注颜色 MUST 引用既有状态色令牌，MUST NOT 为标注新增色值。

#### Scenario: 点按动作标出位置

- **WHEN** 报告里某一步是 `adb_tap`，入参为 `{"nx":0.12,"ny":0.333}`
- **THEN** 该截图与详情里在归一化 (0.12, 0.333) 处出现点标记
- **AND** 详情里的输出写明「点 (0.12, 0.333)」

#### Scenario: 滑动动作画出方向

- **WHEN** 报告里某一步是 `adb_swipe`，入参为 `nx1/ny1/nx2/ny2`
- **THEN** 该截图上出现起点标记与指向终点的箭头

#### Scenario: 关闭标注

- **WHEN** 用户把「标注」开关切到关
- **THEN** 截图墙上的标注消失
- **AND** 截图与意图标题仍照常显示

### Requirement: 验收帧不画断言框

验收帧 MUST 只呈现验收截图、「验收」角标、断言原文与结论，MUST NOT 在截图上画任何代表被断言控件/文本/弹窗的框——报告文档里没有 bbox 数据，MUST NOT 用猜测坐标伪造。验收帧 MUST 以验收角标与语义色边框与执行帧区分，MUST NOT 用虚线（虚线是平台装饰语言的保留线型）。

#### Scenario: 验收帧只有断言文字

- **WHEN** 用户切到「验收」档
- **THEN** 每帧显示验收截图、角标与断言原文
- **AND** 截图上没有任何断言框

### Requirement: 报告在平台内按三个页签渲染

测试报告查看视图 MUST 在平台内渲染，由测试报告工作台通过查询参数 `/reports?run={run}&name={name}` 打开，MUST NOT 新增独立的报告详情路由，MUST NOT 用 iframe 嵌入 HTML，MUST NOT 新开标签页载入离线文件。

页签 MUST 为「报告 / 截图 / 概览」三个：概览只给运行事实、验收事项与工具分布；报告仍是子目标 → 角色 → 工具卡的折叠结构，且每个子目标标题行 MUST 同时给出调用次数与角色数；截图是新增的截图墙页签。

原来的「阶段」「事件流」「原始记录」三个页签 MUST NOT 再出现在页签条上：阶段信息已并入报告的子目标标题行；事件与原始记录只落盘与保留接口，MUST NOT 在报告页展示。

页签 MUST 复用平台设计令牌与既有 doodle 组件；页面 MUST NOT 引入独立的全局样式表或第二个字体加载入口。

#### Scenario: 平台内打开报告

- **WHEN** 用户从测试报告工作台点开一行新报告
- **THEN** 路由仍为 `/reports`，只带 `run` 与 `name` 查询参数，报告覆盖在工作台之上
- **AND** 页签依次为报告、截图、概览

#### Scenario: 概览与轨迹各司其职

- **WHEN** 用户切到「概览」
- **THEN** 只看到运行事实、验收事项与工具分布，不出现时间轴

#### Scenario: 刷新与分享同一地址

- **WHEN** 用户刷新该地址，或把地址发给另一位有权查看的同事
- **THEN** 两人都能直接打开同一份报告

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

### Requirement: 取消任务的报告对创建者可见

被用户取消（`cancelled`）的任务，只要结果里带报告定位，其报告文档与截图 MUST 对**任务创建者**可读，MUST NOT 因为「取消任务不进入报告台账」而返回 404。非创建者 MUST 仍然得到 404，MUST NOT 通过取消任务的定位读到别人的报告。

报告台账（`/api/reports/`）的收口口径不变：取消任务仍不出现在台账行里，只能从任务清单进入。

#### Scenario: 从任务清单打开取消任务的报告

- **WHEN** 任务创建者在任务清单里点开一条已取消任务的报告
- **THEN** 报告文档与截图正常返回，能看到取消前已执行的阶段与调用
- **AND** 报告台账里仍然没有这条任务

#### Scenario: 他人打不开取消任务的报告

- **WHEN** 另一位用户用同样的 `run` 与 `name` 请求该报告
- **THEN** 响应为 404
