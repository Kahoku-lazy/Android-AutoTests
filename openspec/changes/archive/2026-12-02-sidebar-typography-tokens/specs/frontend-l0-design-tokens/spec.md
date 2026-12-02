## MODIFIED Requirements

### Requirement: 字号刻度为三档（正文 20 / 标题 24 / 小标签 16）

`shared/styles/tokens.css` 的字号刻度 MUST 表达三档排版：**正文 20px**（`--font-size-sm`，`body` 默认字号且字重 700）、**标题 24px**（`--font-size-xl`，页面标题；`--font-size-lg` 为 20px 的段落标题）、**状态与小标签 16px**（`--font-size-xs`，状态胶囊、注释、时间戳、表头、按钮文字；`--font-size-md` 同为 16px，用于卡片标题、表单标签与子级导航）。三档之外 MUST 保留数字与展示级档位 `2xl` 32px、`42` 42px、`3xl` 48px，并 MUST 保留**导航 18px**（`--font-size-18`，唯一消费点为 L1 侧栏一级导航项；2026-12-02 由需求方指定，用于在 16 与 20 之间取一档更紧凑的导航字号）。

任何 UI 文本字号 MUST 取自上述刻度令牌，MUST NOT 低于 16px，MUST NOT 写 `font-size` 字面量；图形 / 展示级例外仅限树节点图标 18px、空态 emoji 40px、404 数字 96px。

#### Scenario: 正文为 20px 加粗

- **WHEN** 读取 `body` 与任一正文段落（表格单元格、卡片描述、表单输入框）的计算样式
- **THEN** `font-size` 为 20px、`font-weight` 为 700

#### Scenario: 标题为 24px

- **WHEN** 读取页面标题与章节标题的计算字号
- **THEN** 页面标题为 24px，章节标题为 20px

#### Scenario: 状态与小标签为 16px

- **WHEN** 读取状态胶囊、时间戳、表格列头、Badge 与按钮文字的计算字号
- **THEN** 均为 16px

#### Scenario: 侧栏一级导航为 18px

- **WHEN** 读取 L1 侧栏一级导航项（仪表盘 / 平台助手 / 数据与 AI任务 分组下的入口）的计算字号
- **THEN** 为 18px，取 `--font-size-18` 经 `--app-size-18` 别名
- **AND** 该档的唯一消费点是侧栏一级导航，其它位置 MUST NOT 引用

#### Scenario: 字号下限抬到 16px

- **WHEN** 静态检索样式文件中的 `font-size` px 字面量与 SVG 文本的 `font-size` 属性
- **THEN** 不存在低于 16px 的文本字号，除已登记的图形 / 展示级例外
