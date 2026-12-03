## MODIFIED Requirements

### Requirement: Recent activity board reserves ten item slots

块 03「助手概览」内的最近动态区 MUST 最多渲染最新十条活动。该区 MAY 采用单列或双列槽位排布，但 MUST 一屏可见、MUST NOT 出现内部滚动条、MUST NOT 把列表撑成无上限。条目不足十条时 MUST NOT 塌缩成一条高度，也 MUST NOT 因此隐藏「查看历史」入口；若返回超过十条，超出部分 MUST 仅能通过历史入口查看。标题行 MUST 提供「查看历史」按键。该区 MUST 位于块 03 主视图之下，MUST NOT 再独占一个章节。

#### Scenario: Empty board still occupies ten slots

- **WHEN** 用户打开仪表盘且活动接口返回空数组
- **THEN** 最近动态区仍占据与有数据时相当的高度
- **AND** 区内展示「暂无活动记录」（或语义等价空态文案）

#### Scenario: Fewer than ten items keep the reserved height

- **WHEN** 活动接口返回 3 条记录
- **THEN** 块 03 渲染这 3 条
- **AND** 该区不塌缩成行高，也不出现内部滚动

#### Scenario: Board never shows more than ten items

- **WHEN** 活动接口在默认查询下返回 10 条
- **THEN** 主屏恰好展示这 10 条且无需滚动即可看到全部十条标题行
- **AND** 不出现第 11 条

## ADDED Requirements

### Requirement: 活动条目把状态做成彩色标签

块 03 的最近动态条目 MUST 把任务状态呈现为**独立标签**，位置在任务标题右侧。标签文案 MUST 为中文：success → 成功、failed → 失败、running → 进行中、interrupted → 中断、cancelled → 已取消、idle → 未执行。成功 MUST 用绿色（成功态令牌），失败 MUST 用红色（危险态令牌），其余 MUST 用中性色。标签与条目标题 MUST 使用正文鸿蒙字体；「查看历史」按钮 MUST 使用手绘字体、字号 `--app-size-18`；条目标题字号 MUST 为 --app-size-md（16px），MUST NOT 使用两行「标题 + 状态」的堆叠写法。状态 MUST 由统计响应与活动接口的 status 字段提供，MUST NOT 由前端解析 detail 文案得到。

#### Scenario: 失败任务显示红色标签

- **WHEN** 最近动态中出现一条 status 为 failed 的助手任务
- **THEN** 标题右侧出现红色「失败」标签
- **AND** 该条不再渲染「状态: failed」这样的第二行文案

#### Scenario: 成功任务显示绿色标签

- **WHEN** 最近动态中出现一条 status 为 success 的助手任务
- **THEN** 标题右侧出现绿色「成功」标签

#### Scenario: 状态来自结构化字段

- **WHEN** 检查活动接口的返回
- **THEN** 条目含 status 字段，其值为上述六种状态之一
- **AND** 前端不依赖 detail 的文案前缀判断状态

### Requirement: 状态标签带前置符号与两像素描边

每个状态标签 MUST 在文案前带一个符号：success → ✓（绿色）、failed → ✕（红色），其余状态 MUST 各带一个可辨识的中性符号（running → ⟳、interrupted → ⏸、cancelled → ⊘、idle → ○），MUST NOT 让「已取消」等状态与失败共用同一个符号。符号 MUST 对读屏隐藏（`aria-hidden`），标签的可读文案仍为中文。标签外框 MUST 为 2px 描边；成功与失败的外框 MUST 取各自状态色，其余状态的外框 MUST NOT 呈现为主题墨色实框。

#### Scenario: 标签带状态符号

- **WHEN** 用户查看一条失败与一条成功的活动
- **THEN** 失败标签为红色、文案前带红色叉
- **AND** 成功标签为绿色、文案前带绿色勾
- **AND** 已取消带中性符号，与失败符号不同

#### Scenario: 标签描边为两像素

- **WHEN** 检查任一状态标签的外框
- **THEN** 描边宽度为 2px
- **AND** 已取消等中性标签的外框不是黑色实框
### Requirement: 条目按「时间 · 圆点 · 标题 · 状态」一行排布

最近动态的每条活动 MUST 按同一行从左到右排布：时间、圆点、标题、状态标签，MUST NOT 把时间推到行尾右对齐。该区 MUST NOT 再画垂直虚线轨道（原时间轴虚线已下线），条目之间 MUST 仅靠行距分隔。时间 MUST 使用等宽数字与常规字重，颜色为次要文字色。

#### Scenario: 时间在标题之前

- **WHEN** 用户查看任一条最近活动
- **THEN** 该行从左到右依次为时间、圆点、标题、状态标签
- **AND** 时间不再出现在行的最右侧

#### Scenario: 不再有垂直轨道线

- **WHEN** 检查最近动态列表
- **THEN** 列表内不存在垂直虚线轨道
- **AND** 相邻条目之间只留行距，不出现贯穿的连接线