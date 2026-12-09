# dashboard-ai-usage Specification

## Purpose

约定仪表盘块 02「AI 用量」用五张小卡加一张周图展示平台全部已入账模型的 token 与费用：累计用量、今日用量、缓存命中率、总费用、今日费用；周图只覆盖以今天为终点的近 7 天，按账本日期分桶。

## Requirements

### Requirement: 后端持久化 AI 消息 token 用量

系统 SHALL 在 AI 对话流式回复持久化时，记录该条 assistant 消息的输入 token 与输出 token，并记录模型名。

#### Scenario: 对话回复记录 token

- **WHEN** 一次 AI 流式回复完成并落库
- **THEN** 该 assistant 消息的输入 token 与输出 token 字段为该轮回复的累计值，模型名字段非空

#### Scenario: 历史消息无用量

- **WHEN** 修复前已存在的历史消息被读取
- **THEN** 其 token 字段保持 0，不影响统计接口按 0 参与汇总

### Requirement: 后端持久化 AI 消息缓存命中

系统 SHALL 记录该条 assistant 消息的缓存命中 token 数与缓存写入 token 数（模型 API 返回时）。

#### Scenario: 缓存命中落库

- **WHEN** 模型 API 返回缓存命中用量
- **THEN** 该 assistant 消息的缓存命中 token 字段为该轮累计值

### Requirement: 仪表盘提供 AI 用量统计接口

系统 SHALL 在仪表盘统计接口的 `ai_usage` 中提供任务数量、输入 token、输出 token、合计 token、缓存命中 token、缓存命中率、平均每任务 token 与平台费用，且均分「今日 / 累计」。输入、输出、缓存命中与费用 MUST 来自 `ai_usage_records` 全表，MUST NOT 读取已删除的 `task_usage_hourly`，MUST NOT 按当前用户过滤账本行。今日 MUST 指 `occurred_at` 落在当前日期。任务数量 MUST 只计当前用户创建的 `assistant_sop` 任务，MUST NOT 改用账本调用次数，MUST NOT 计入其他用户创建的任务。平台费用 MUST 为已计价行的人民币费用之和，精度到小数点后 8 位；未计价行 MUST 另以 token 合计返回，MUST NOT 计入费用。MUST NOT 用任务上的 token 列或任务费用列作为这组数字。近 7 日的 Token 曲线与费用曲线 MUST 按同一账本、以 `occurred_at` 的日期分桶。

#### Scenario: 统计接口返回 AI 用量

- **WHEN** 用户请求仪表盘统计接口
- **THEN** 响应含 `ai_usage`，其 token、缓存命中、缓存命中率、平均每任务 token 与平台费用各含 `today` 与 `total`
- **AND** 平台费用来自账本已计价行，不来自小时表

#### Scenario: 缓存命中率除零

- **WHEN** 输入 token 总数为 0
- **THEN** 缓存命中率为 0，不报错

#### Scenario: 两个角色的费用并进同一份

- **WHEN** 同一任务的执行角色与验收角色各产生一笔已计价账本行
- **THEN** 平台费用等于这两笔之和，不按角色拆成两份账单

#### Scenario: 不可见智能体的用量仍进平台合计

- **WHEN** 账本中存在不属于当前查看者可见范围的已计价行
- **THEN** 该行的 token 与费用仍进入平台合计

#### Scenario: 未计价消耗单独可见

- **WHEN** 今日有 token 大于 0 且计价状态为未计价的账本行
- **THEN** 这些 token 出现在未计价合计中
- **AND** 平台费用不包含这些行

#### Scenario: 任务数量只计本人

- **WHEN** 当前用户与另一用户各创建了一条 `assistant_sop` 任务
- **THEN** 当前用户看到的任务数量只计自己创建的那一条
- **AND** 两条任务产生的账本 token 与费用都进入平台合计

### Requirement: Voice 数据链已退役

仪表盘 MUST NOT 再渲染「Voice」切换控件，MUST NOT 再渲染「Voice 来源 Token 消耗」图表；统计接口 MUST NOT 再返回 `charts.ai_tokens.voice_by_model`。Voice 来源的聚合 MUST NOT 再被任何一次统计请求执行。

#### Scenario: 页面不存在 Voice 控件

- **WHEN** 用户查看「AI 用量」章节的用量趋势图
- **THEN** 图上没有「全部 / Voice」切换控件
- **AND** 章节内没有「Voice 来源 Token 消耗」图表

#### Scenario: 响应不含 Voice 分线

- **WHEN** 检查统计响应的 `charts.ai_tokens`
- **THEN** 不存在 `voice_by_model` 键

### Requirement: AI 用量块只保留一张近 7 天周图

块 02 的「AI 用量」SHALL 在五张小卡下方承载**恰好一张**图表：近 7 天「每日用量与费用」。该图横轴 MUST 为以**当天为终点**的近 7 个自然日（`MM/DD`），MUST NOT 取更早的历史，MUST NOT 出现未来日期；纵轴 MUST 双轴：左轴为 token（紧凑单位）、以柱呈现，右轴为费用、以赭橙虚线呈现（赭橙 `#b2710c`，与失败态红色区分）；图例 MUST 为具体模型名，费用以单条折线或等价单系列呈现；图例字号 MUST 为 20px。块内 MUST NOT 出现第二张用量图，MUST NOT 出现「今日 Token 与费用」逐小时图。翻周控件 MUST 恒为置灰不可用状态（后端不提供周偏移参数），MUST NOT 用假数据或本地缓存伪造上一周。

#### Scenario: 只有一张周图

- **WHEN** 用户查看块 02
- **THEN** 五张小卡下方只有一张图表，横轴为近 7 天且最后一个刻度是当天
- **AND** 不存在「今日 Token 与费用」图

#### Scenario: 翻周按钮置灰

- **WHEN** 用户查看块 02 的周图标题栏
- **THEN** 上一周与下一周控件均为 disabled，点击不改变横轴
- **AND** 图表不会切到 7 天之前的数据

#### Scenario: 图例为模型名

- **WHEN** 用户查看周图图例
- **THEN** 图例项为参与统计的模型名（受系列上限约束）
- **AND** 费用以独立图例项标注

### Requirement: AI 用量五张小卡

块 02 SHALL 以**五张并列小卡**呈现用量与费用：按序为总用量、总费用、输入 Token、输出 Token、平均缓存命中率。每张卡 MUST 为白色卡底的工作流卡形态（虚线描边、近直角、顶部一条胶带装饰），含居中的卡名与两行明细（累计、今日）。数值口径、币种切换与「纯展示」约束分别由下列场景约束。
#### Scenario: 五张小卡的顺序与两行明细

- **WHEN** 用户打开仪表盘且 AI 用量数据加载完成
- **THEN** 块 02 出现五张小卡，顺序为总用量、总费用、输入 Token、输出 Token、平均缓存命中率
- **AND** 每张卡有两行明细，分别给累计值与今日值

#### Scenario: 当天 Token 用量不取平均

- **WHEN** 当天 token 合计为 12,345,678 且当天任务数为 4
- **THEN** 今日用量显示 `12.35M`，MUST NOT 显示按任务数平均后的数值

#### Scenario: 小数值不被抹平

- **WHEN** 某卡累计为 5,200 token、今日为 1,200 token
- **THEN** 两行分别显示 `5.2K` 与 `1.2K`
- **AND** MUST NOT 显示 `0.00M`

#### Scenario: 十亿级用量升档到 B

- **WHEN** 某卡今日 token 合计为 2,300,000,000
- **THEN** 今日值显示 `2.30B`

#### Scenario: 费用按累计与当天拆分

- **WHEN** 累计已计价费用为 5.64520228 元、当天费用为 2.66 元
- **THEN** 「总费用」卡的两行分别对应累计与当天，均按三位有效数字显示且不使用科学计数法
- **AND** 「输入 / 输出 Token」卡不重复承载费用

#### Scenario: 切换美元只改显示

- **WHEN** 总费用库存为 6.71320000 元，展示汇率为 6.7132，用户点击「AI 用量」标题旁的币种按钮
- **THEN** 卡上费用显示为美元换算值及美元单位
- **AND** 库存仍为 6.71320000 元，切回后显示恢复人民币口径
- **AND** 五张小卡内部都不存在币种按钮

#### Scenario: 命中率与未计价 token 的显示口径

- **WHEN** 平均缓存命中率为 80.47，且存在 1,200 个未计价 token
- **THEN** 命中率显示为 `80.5%`
- **AND** 未计价 token 数量可见地标出，对应费用 MUST NOT 显示成 0 元

#### Scenario: 卡名居中且三档字号分明

- **WHEN** 用户查看任一小卡
- **THEN** 卡名水平居中，字号 20px
- **AND** 「累计 / 今日」标签为 18px、其后数值为 20px 且为青墨混色
- **AND** 卡名与明细均使用手绘字体

#### Scenario: 小卡没有跳转

- **WHEN** 用户点击任一小卡卡面
- **THEN** 路由不改变
- **AND** 卡片不带 `role="button"`，不进入可聚焦激活态

### Requirement: AI 用量块的数值配色

块 02 五张小卡的数值 MUST 为**深蓝色**（`--color-blue-27`，白底上 MUST NOT 使用浅蓝或渐变文字，避免数字在小字号下读不动），数值 MUST 使用卡片数字字体与等宽数字（tabular）显示。数值与白底的计算对比度 MUST 不低于 4.5:1。字段名与「今日 / 累计」标签 MUST 为次要文字色；卡名 MUST 使用卡片标题字体。

#### Scenario: 小卡数值为深蓝色

- **WHEN** 用户查看五张小卡的数值
- **THEN** 数值为深蓝色实色（`--color-blue-27`），不是浅蓝，也不是渐变文字
- **AND** 数值对白底的对比度不低于 4.5:1

#### Scenario: 标签与数值分色

- **WHEN** 用户查看任一小卡
- **THEN** 卡名为卡片标题字体，数值为数字字体
- **AND** 「今日 / 累计」等等级标签为次要色

### Requirement: 用量数值拆成数字与单位，费用带币种符号

五张小卡的每个数值 MUST 拆成**数字段**与**单位段**分别排版：数字段 MUST 使用卡片数字字体（--app-font-card-number），单位段（M / B / K / %）MUST 使用手绘字体（--app-font-card-title）；两段 MUST 同为深紫色，字号 MUST 同为 --app-size-lg。费用卡的两个数值 MUST 带币种符号：人民币为 ¥、美元为 $，符号 MUST 随币种切换同步变化，且 MUST 与数值连写在同一数字段内。

#### Scenario: 数字与单位分属两种字体

- **WHEN** 用户查看「总用量」卡的「累计：165.03M」
- **THEN** 165.03 为卡片数字字体、M 为手绘字体
- **AND** 数字为青色、单位为紫色，两者之间有空隙

#### Scenario: 费用带币种符号

- **WHEN** 用户查看「总费用」卡且当前币种为人民币
- **THEN** 两个数值分别显示为 ¥ 开头的金额
- **AND** 切到美元后符号变为 $，金额按展示汇率换算
#### Scenario: 悬停提示按用途分色

- **WHEN** 用户把指针移到周图某一天上
- **THEN** 提示里模型名为墨色，token 数为青色，费用为赭橙色
- **AND** token 数与费用各自带单位说明，不靠位置猜测哪一个是钱
