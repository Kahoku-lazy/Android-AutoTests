## MODIFIED Requirements

### Requirement: 仪表盘信息层级字号

仪表盘页面 MUST 按全局三档刻度表达层级：大标题（平台概览 / AI 用量等章节标题）20px；卡片与区块标题 16px；其余文本（描述、字段名、时间、标签）20px。

大标题与数值（如 KPI 的 28px 数字）MUST NOT 因本口径改动。

图表内部绘制文字（ECharts 轴标签与图例）不在本要求范围内。

#### Scenario: 卡片标题与正文分档

- **WHEN** 用户打开仪表盘
- **THEN** 「在线设备」「DEEPSEEK 账单」「用量趋势」等标题为 16px
- **AND** 「核心指标实时更新」「当天用量」等文本为 20px

#### Scenario: 大标题与数值不变

- **WHEN** 用户打开仪表盘
- **THEN** 「平台概览」「AI 用量」仍为 20px
- **AND** KPI 数值仍为 28px
