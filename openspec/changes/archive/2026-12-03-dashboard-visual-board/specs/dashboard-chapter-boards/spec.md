## REMOVED Requirements

### Requirement: Dashboard content is organized into three chapter boards

**Reason**: 章节钉板信息架构被整体替换为单列台账（见新增能力 `dashboard-visual-board`）。三个章节头、章节子标题与章节外壳在新版式中都不再存在，该需求描述的结构已无对应实现。

**Migration**: 页级版式改由 `dashboard-visual-board` 的「仪表盘主内容区为单列台账」约定：第一行通栏指标卡组，其下三行分别为平台测试用例数量、AI 用量、助手概览。

### Requirement: Chapter headers expose hierarchy with doodle cues

**Reason**: 章节头（模块色方标 + 英文 eyebrow + 中文标题 + 硬偏移阴影）随章节板一起移除，新式样的层级由左侧标签列的区块序号与区块名称表达。

**Migration**: 层级表达改由 `dashboard-visual-board` 的「区块行标签带手绘序号且不带折叠指示」约定；区块序号复用测试报告的手绘描边数字。

### Requirement: Existing KPI cards and APIs remain the data surface

**Reason**: 该需求把「只读数据面」绑定在章节板版式上叙述（含章节子区、元素类 KPI 退役等历史上下文）。约束本身仍然有效，但需随版式重写，不能在已删除的章节结构上保留。

**Migration**: 保留的约束改由 `dashboard-visual-board` 的「仪表盘仍是只读数据面」承接：只请求统计与活动两个只读接口、计数一律取自统计响应。用例项目维度的聚合改由 `dashboard-case-project-cards` 以柱状图约定。

### Requirement: Chapter headers omit summary chips

**Reason**: 章节头不再渲染，「章节头不出现 chip」失去作用对象。旧版仅允许存在的「用例数 chip」随章节头一起消失，其承载的用例总数改由块 01 标题右侧的「共 N 条」文字展示。

**Migration**: 用例总数改由 `dashboard-case-project-cards` 的用例库柱状图块约定，以标题右侧既有文字位展示；页面 MUST NOT 再出现任何汇总 chip。

### Requirement: Platform ops chapter includes task count card

**Reason**: 「任务数量」卡被取消，第五张卡换成「模型配置」；「平台概览」章节也不存在了。

**Migration**: 五张卡的内容与顺序、模型配置卡的可进入性由 `dashboard-visual-board` 的「指标卡组固定五张且顺序固定」约定；模型配置计数对所有登录用户返回的接口口径由 `dashboard-ops-overview` 约定。

### Requirement: Overview inserts an operator-only configuration group

**Reason**: 「运营配置」子区（用户管理 + 模型配置两张卡）移除。模型配置改为所有人可见的第五张指标卡，用户管理不再出现在仪表盘。

**Migration**: 见 `dashboard-ops-overview`：模型配置计数改为对所有登录用户返回；`/ops/users` 仍只能从侧栏进入，不再有仪表盘入口卡。

### Requirement: Chapter shells are solid while metric cards stay dashed

**Reason**: 章节外壳不存在，该需求的对照关系（章节实线 vs 卡虚线）失去一半；同时新版式要求指标卡改为**实线描边**，与该需求的「卡保持虚线」相反。

**Migration**: 新口径见 `dashboard-visual-board` 的「指标卡为白底实线描边且无阴影」：卡片实线描边、白底、无阴影；区块之间用 1px 分隔线而非外壳。
