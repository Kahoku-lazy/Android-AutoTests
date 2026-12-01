## ADDED Requirements

### Requirement: 平台账单卡

仪表盘「AI 用量」区块 SHALL 以一张「平台账单」卡呈现用量与费用，MUST NOT 再渲染五张并列 KPI 卡。卡片层级 MUST 为：主指标缓存命中率（百分比、1 位小数）；其下两行明细，第一行「当天用量」「当天费用」，第二行「总用量」「总费用」。该卡副标题 MUST 为「平台」。当天用量与总用量 MUST 以 token 合计量为主数值，按百万（M）单位、保留 2 位小数，MUST NOT 除以任务数。费用 MUST 取账本已计价费用，按三位有效数字显示，MUST NOT 使用科学计数法。默认单位为人民币；切换到美元后数值 MUST 按库存人民币与所显示汇率换算，切换 MUST NOT 改写库存字段。该卡 MUST 为纯展示卡：MUST NOT 渲染「进入」按钮，MUST NOT 绑定跳转路径，MUST NOT 具备可点击交互形态。未计价 token 大于 0 时 MUST 可见地标出该数量，MUST NOT 把对应费用显示成 0 元。

#### Scenario: 单张账单卡的层级

- **WHEN** 用户打开仪表盘且 AI 用量数据加载完成
- **THEN** 「AI 用量」区块出现一张标题为「平台账单」的卡，主指标为缓存命中率
- **AND** 主指标下方两行依次为「当天用量 / 当天费用」、「总用量 / 总费用」
- **AND** 页面上不存在五张并列的用量与费用 KPI 卡

#### Scenario: 当天 Token 用量不取平均

- **WHEN** 当天 token 合计为 12,345,678 且当天任务数为 4
- **THEN** 「当天用量」显示 `12.35M`，MUST NOT 显示按任务数平均后的数值

#### Scenario: 费用按累计与当天拆分

- **WHEN** 累计已计价费用为 5.64520228 元、当天费用为 2.66 元
- **THEN** 「总费用」显示 `5.65 元`，「当天费用」显示 `2.66 元`

#### Scenario: 切换美元只改显示

- **WHEN** 总费用库存为 6.71320000 元，展示汇率为 6.7132，用户切换到美元
- **THEN** 总费用显示为 1 美元量级的换算值，库存仍为 6.71320000 元

#### Scenario: 账单卡没有进入控件

- **WHEN** 用户查看或点击「平台账单」卡
- **THEN** 卡内不存在「进入」按钮
- **AND** 卡片不带 `role="button"`，不进入可聚焦态，点击不改变路由

### Requirement: Voice 数据链已退役

仪表盘 MUST NOT 再渲染「Voice」切换控件，MUST NOT 再渲染「Voice 来源 Token 消耗」图表；统计接口 MUST NOT 再返回 `charts.ai_tokens.voice_by_model`。Voice 来源的聚合 MUST NOT 再被任何一次统计请求执行。

#### Scenario: 页面不存在 Voice 控件

- **WHEN** 用户查看「AI 用量」章节的用量趋势图
- **THEN** 图上没有「全部 / Voice」切换控件
- **AND** 章节内没有「Voice 来源 Token 消耗」图表

#### Scenario: 响应不含 Voice 分线

- **WHEN** 检查统计响应的 `charts.ai_tokens`
- **THEN** 不存在 `voice_by_model` 键

## MODIFIED Requirements

### Requirement: AI 用量区块承载用量趋势图

「AI 用量」章节 SHALL 在账单卡下方，以一个「用量趋势」子标题分隔后，承载两张图表，顺序 MUST 为：近 7 日 Token 与费用（按模型分线）、今日 Token 与费用（逐小时、双轴）。「趋势与动态」章节 MUST NOT 再出现任何用量类图表。

#### Scenario: 用量趋势图集中在 AI 用量区块

- **WHEN** 用户打开仪表盘并查看「AI 用量」章节
- **THEN** 账单卡下方依次出现「近 7 日 Token 与费用」与「今日 Token 与费用」两张卡
- **AND** 两张卡之间由「用量趋势」子标题分隔
- **AND** 章节内不存在第三张用量图

#### Scenario: 趋势与动态不再含用量图

- **WHEN** 用户查看「趋势与动态」章节
- **THEN** 该章节只有助手任务卡、任务执行结果与最近动态
- **AND** 页面不存在重复的用量或费用图表

## REMOVED Requirements

### Requirement: 仪表盘展示 AI 用量区块

**Reason**: 五张并列 KPI 卡被单张「平台账单」卡取代：同一条账单被拆成五块后读不出「先看命中率、再看当天、最后看累计」的层级。

**Migration**: 行为由本变更新增的「平台账单卡」承接；旧的五张卡不再渲染，响应字段不变。
