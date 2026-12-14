## ADDED Requirements

### Requirement: 项目表字号只有三档

用例项目表的文本字号 MUST 只取三档：**标题 18px/700**（页头标题、分组行）、**正文 16px/400**（表头、普通单元格、输入与下拉值）、**标签 14px/400**（胶囊、计数、分组页签、辅助说明）。表头 MUST 为 16px/400，MUST NOT 大于正文档。编号列 MUST 继续使用等宽字体，但字号 MUST 为 16px、字重 MUST 为 400；模块列与标题列 MUST 同为 16px/400。更新时间列 MAY 取 14px 元信息档。按键 MUST 为 16px/400（与字段 label 同档），分组行的组名 MAY 加粗为 700。面包屑与「返回项目列表」键的字号字重 MUST 保持 16px/800，不受本要求约束。

#### Scenario: 表头与正文同档

- **WHEN** 打开任一项目的用例表并量测计算样式
- **THEN** 表头 `font-size` 为 16px、`font-weight` 为 400
- **AND** 普通单元格 `font-size` 为 16px、`font-weight` 为 400

#### Scenario: 编号与模块不再降档

- **WHEN** 量测编号列与模块列的计算样式
- **THEN** 两者 `font-size` 均为 16px
- **AND** 编号列的字族为等宽字体、字重为 400

#### Scenario: 胶囊与页签走标签档

- **WHEN** 量测行内胶囊（优先级 / 系统 / 业务 / 步骤）与分组页签的计算样式
- **THEN** 两者 `font-size` 均为 14px、`font-weight` 均为 400

#### Scenario: 面包屑与返回键不受影响

- **WHEN** 量测页内面包屑与「返回项目列表」键的计算样式
- **THEN** 两者的 `font-size` 为 16px、`font-weight` 为 800
