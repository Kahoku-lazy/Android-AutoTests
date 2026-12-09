# dashboard-activity-timeline Specification

## Purpose

定义仪表盘「最近活动」主屏十条可视槽与历史弹层：用户能在固定高度内扫最近十条，并通过按键分页查看更早的只读活动。

## Requirements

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

### Requirement: History control opens a paged activity dialog

最近活动标题行 MUST 提供「查看历史」按键。激活后 MUST 打开本页弹层（MUST NOT 新增路由或侧栏入口）。弹层 MUST 从同一活动接口拉取默认十条之后的记录（或首屏之后的分页），并允许继续向后翻页直到该窗口内没有更多条目。关闭弹层 MUST 回到仪表盘且不改变主屏已展示的十条。

#### Scenario: Open history from the timeline header

- **WHEN** 用户在最近活动标题行激活「查看历史」
- **THEN** 出现标题为「活动历史」（或语义等价）的弹层
- **AND** 浏览器地址仍为 `/dashboard`

#### Scenario: History lists older items beyond the board

- **WHEN** 合并后的活动窗口超过 10 条且用户打开历史弹层
- **THEN** 弹层列出第 11 条及之后的记录（按时间倒序）
- **AND** 主屏十条保持不变

#### Scenario: History empty when nothing older exists

- **WHEN** 合并窗口不超过 10 条且用户打开历史弹层
- **THEN** 弹层展示空态，说明没有更多历史记录

### Requirement: Activities endpoint stays read-only with offset pagination

`GET /api/dashboard/activities/` MUST 保持登录可读、信封 `{status, data}` 且 `data` 为活动对象数组（非对象包裹）。未传查询参数时 MUST 返回时间倒序的最新至多 10 条。查询参数 `limit` 与 `offset` SHALL 为非负整数：`limit` 缺省 10、最大 50；`offset` 缺省 0。非法值 MUST 以 HTTP 400 返回明确 `message`，MUST NOT 静默改写成默认值。系统 MUST NOT 提供写方法。

#### Scenario: Default query matches the board page

- **WHEN** 已登录用户请求 `GET /api/dashboard/activities/` 且不带查询参数
- **THEN** HTTP 200 且 `data` 为数组，长度不超过 10
- **AND** 条目按 `time` 倒序

#### Scenario: Offset skips the board page

- **WHEN** 已登录用户请求 `GET /api/dashboard/activities/?offset=10&limit=50`
- **THEN** HTTP 200 且 `data` 为数组
- **AND** 其中条目不与默认请求的前 10 条重复（窗口内不足 10 条时数组可更短或为空）

#### Scenario: Invalid limit is rejected

- **WHEN** 已登录用户请求 `GET /api/dashboard/activities/?limit=0` 或 `limit=51` 或非整数 `limit`
- **THEN** HTTP 400 且响应含明确 `message`

### Requirement: Activity feed lists workflow tasks

活动条目 MUST 只由当前用户创建的工作流任务（`assistant_sop`）构成，`type` MUST 为 `run`，并按 `time` 倒序排列。系统 MUST NOT 返回其他用户创建的任务，MUST NOT 再返回已下线智能体的更新条目，MUST NOT 再查询已删除的测试执行表，MUST NOT 把已退役的设备执行或用例编写任务写入活动流。窗口上限 MUST 为 100 条，分页在该窗口内切片。每条 MUST 含 `type`、`action`、`time`（`YYYY-MM-DD HH:MM`）；`detail` MAY 省略。

#### Scenario: Task card appears as a run activity

- **WHEN** 当前用户创建了一条工作流任务
- **THEN** 活动数组中出现 `type` 为 `run` 的条目
- **AND** `action` 含该任务标题（无标题则用目标或「未命名任务」）

#### Scenario: Agent update remains an agent activity

- **WHEN** 历史数据中仍有已下线智能体的更新记录
- **THEN** 活动数组中不出现 `type` 为 `agent` 的条目

#### Scenario: Retired task kinds do not appear

- **WHEN** 同时存在工作流任务与已退役的设备执行或用例编写任务
- **THEN** 活动数组只含工作流任务

#### Scenario: 其他用户的任务不出现

- **WHEN** 另一用户创建了一条工作流任务
- **THEN** 当前用户的活动数组不包含该任务

### Requirement: 首屏活动随统计接口返回

统计接口的响应 MUST 包含 `recent_activities` 字段，给出最近的平台活动列表（默认 10 条），供时间线首屏直接渲染。前端首屏 MUST NOT 再单独请求活动端点。`GET /api/dashboard/activities/` MUST 保留，只承担「查看历史」的翻页请求，其参数与返回结构不变。

#### Scenario: 首屏一次请求拿全

- **WHEN** 打开仪表盘首屏
- **THEN** 只发出一次 `/api/dashboard/stats/` 请求
- **AND** 响应中的 `recent_activities` 用于渲染最近活动列表

#### Scenario: 历史翻页仍走活动端点

- **WHEN** 用户点击「查看历史」并翻页
- **THEN** 请求 `/api/dashboard/activities/`，携带 `offset` 与 `limit`
- **AND** 返回结构与该端点改造前一致

### Requirement: 活动历史弹窗呈现任务状态

活动历史弹窗的行 MUST 与看板条目同样呈现任务状态（成功 / 失败 / 进行中 / 中断 / 已取消 / 未执行），状态缺失时 MUST NOT 显示空徽标。

#### Scenario: 失败任务在历史中仍标失败

- **WHEN** 看板条目显示「失败」徽标，用户点击「查看历史」
- **THEN** 历史弹窗中同一任务的行动作行同样显示「失败」徽标
- **AND** 徽标配色与看板一致

#### Scenario: 无状态的活动不渲染徽标

- **WHEN** 某历史活动没有状态字段
- **THEN** 该行不渲染状态徽标，也不留空占位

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
