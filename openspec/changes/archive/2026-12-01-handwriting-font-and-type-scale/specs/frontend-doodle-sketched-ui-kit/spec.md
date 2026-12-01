## MODIFIED Requirements

### Requirement: 输入框四态与 label

在 `.sketch-kit` 作用域内，输入框（`el-input` / `el-select` 输入区 / `el-textarea`）MUST 使用 `1.5px` 浅墨虚线边框、`box-shadow: none`、`min-height: 36px`；hover 与 focus 时边框加深；focus MUST 与按钮使用同一套焦点指示（`2px` outline + `2px` offset），且内层控件 MUST 显式 `outline: none`，使焦点框只出现一次；`disabled` 时为浅纸底 + 最淡虚线 + 次要文字色；多行框 MUST 使用同一虚线并允许纵向缩放。字段 label MUST 与动作按钮文字同档（`--app-size-md` = 16px）、颜色取墨色 `--ink`、不写字距；MUST NOT 使用 16px 以下的字号，也 MUST NOT 再用次级灰当标题色。label 的字距 MUST NOT 继承进输入内容。字段之间的纵向间距 MUST 由 `.sketch-form` 的 `--app-space-md` 统一给出，MUST NOT 依赖元素默认外边距。

#### Scenario: 默认与聚焦

- **WHEN** 作用域内渲染输入框并使其获得焦点
- **THEN** 默认态为浅墨虚线边框、无内发光
- **AND** 聚焦态边框加深，并出现与按钮相同的一套 2px outline（offset 2px）
- **AND** 内层 `input` / `textarea` 不叠加浏览器原生 outline

#### Scenario: 禁用输入框

- **WHEN** 输入框被禁用（如「密钥环境变量」只读展示）
- **THEN** 显示浅纸底 + 最淡虚线边框 + 次要文字色

#### Scenario: 多行框与 label 字号

- **WHEN** 作用域内渲染多行输入与该字段 label
- **THEN** 多行框沿用虚线并可纵向缩放
- **AND** label 字号为 16px（`--app-size-md`）、颜色为墨色，与动作按钮文字同档
