## REMOVED Requirements

### Requirement: 报告区三层分区可折叠且默认收起

**Reason**: 引擎不再渲染 HTML，三层分区的呈现契约由 `report-document-viewer` 承接。

**Migration**: 引擎产出 `*.report.json` 的 `phases`/`steps` 结构；平台查看页按「报告区三层分区可折叠且默认收起」渲染。

### Requirement: 报告区子目标带手绘序号

**Reason**: 手绘序号不再由引擎内联 SVG 产出，改由平台组件绘制。

**Migration**: 序号 SVG 的描边路径与渐变定义迁到前端常量；呈现要求见 `report-document-viewer` 的「报告区子目标带手绘序号」。

### Requirement: 折叠状态可被辅助技术识别且可键盘操作

**Reason**: 折叠交互迁到平台组件。

**Migration**: 由 `report-document-viewer` 的「折叠与页签对辅助技术可识别」约束。

### Requirement: 轨迹页调用行可展开收起

**Reason**: 轨迹页迁到平台内渲染。

**Migration**: 由 `report-document-viewer` 的「报告页提供完整执行链路视图」约束。

### Requirement: 两处标题栏用平台品牌字体渲染且不依赖外部文件

**Reason**: 报告不再是独立单文件，不再需要内嵌品牌字体。

**Migration**: 平台壳已加载平台字体；报告页沿用平台字体，不再内嵌字体副本。

### Requirement: 报告字号只有三档

**Reason**: 字号契约随渲染迁到平台设计令牌。

**Migration**: 报告页字号 MUST 只用平台令牌的 `xs`/`sm`/`md` 三档，由 `report-document-viewer` 的渲染契约约束。

### Requirement: 左侧栏默认占三成且可拖可键盘调整

**Reason**: 报告页不再有独立左栏，统计信息进平台报告页的头部与列表区。

**Migration**: 如仍需对比阅读，用平台既有 `frontend-split-pane` 能力，不在报告页自建拖拽栏。

### Requirement: 报告渲染的唯一数据源 SHALL 是回复的官方内容块

**Reason**: 数据源规则迁到文档产出侧。

**Migration**: 由 `report-document-viewer` 的「报告文档的唯一数据源是回复的官方内容块」约束引擎产出。

### Requirement: 内容块到报告区块的映射 MUST 覆盖五类块且保留顺序

**Reason**: 块映射改由前端按文档字段渲染。

**Migration**: 引擎文档 MUST 保留内容块顺序与类型；前端按类型选组件，顺序由 `steps` 与 `events` 的既有顺序保证。

### Requirement: 报告的用量与耗时 MUST 取自记录本身

**Reason**: 用量与耗时仍在记录侧，但不再由引擎写进 HTML。

**Migration**: 写入 `meta` 与 `summary` 分段，由 `report-document-viewer` 约束。

### Requirement: 报告 MUST 提供完整执行链路视图

**Reason**: 执行链路视图迁到平台查看页。

**Migration**: 见 `report-document-viewer` 的「报告页提供完整执行链路视图」。

### Requirement: 报告 MUST 分页签呈现概览、阶段、事件流与原始记录

**Reason**: 页签由平台查看页实现。

**Migration**: 五页签契约见 `report-document-viewer` 的「报告在平台内按五页签渲染」与「旧版 HTML 报告只读归档」。

### Requirement: 可折叠标题 MUST 具备可辨识的展开指示

**Reason**: 折叠指示随折叠组件迁移。

**Migration**: 见 `report-document-viewer` 的「折叠与页签对辅助技术可识别」。

### Requirement: 更换数据源 MUST NOT 改变既有视觉契约

**Reason**: 视觉契约已由 `report-document-viewer` 重新建立，本条的历史约束不再适用。

**Migration**: 新契约在 `report-document-viewer` 中逐条给出，并保留三层折叠、手绘序号与三档字号。

### Requirement: 语义字段按「标签：值」逐行渲染

**Reason**: 字段渲染改由前端组件负责。

**Migration**: 文档以 `key`/`value` 结构下发，前端按「标签：值」渲染；见 `report-document-viewer` 的「报告正文的 Markdown 与 JSON 由平台渲染」。

### Requirement: JSON 值以高亮缩进结构渲染

**Reason**: JSON 高亮从引擎迁到前端。

**Migration**: 前端用平台既有 `highlight.js` 渲染 JSON，超长折叠；见 `report-document-viewer` 的「报告正文的 Markdown 与 JSON 由平台渲染」。

### Requirement: Markdown 正文渲染为平台样式

**Reason**: Markdown 渲染从引擎迁到前端。

**Migration**: 用平台既有 Markdown 渲染器；引擎文档只下发原文。

### Requirement: 阶段页沿用报告页的阶段层设计

**Reason**: 阶段页由平台查看页实现。

**Migration**: 阶段页签复用平台同一套阶段卡组件；见 `report-document-viewer` 的「报告在平台内按五页签渲染」。

### Requirement: 事件流与原始记录可读且不牺牲完整性

**Reason**: 事件流渲染迁到平台。

**Migration**: 见 `report-document-viewer` 的「事件流与原始记录可读且完整」。

### Requirement: 页头显示这份报告是谁的

**Reason**: 页头改为平台查看页头部，身份来自台账行而非文档。

**Migration**: 报告页头部信息由 `/api/reports/` 行数据与 `meta` 分段组合，见 `report-ai-task-list` 中 SOP / 智能体报告行字段要求。

### Requirement: 报告区分组标题就是这一步的目标

**Reason**: 分组标题改由文档 `phases[].name` 直接下发。

**Migration**: 引擎在文档里直接写分组名，前端不再从标题文本里解析。
