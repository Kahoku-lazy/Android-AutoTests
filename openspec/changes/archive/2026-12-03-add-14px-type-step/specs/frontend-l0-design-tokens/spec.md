## MODIFIED Requirements

### Requirement: Module styles consume registered design tokens

模块样式（`modules/**/*.vue` 的 `<style>` 与 `modules/**/*.css`）中的**语义色与状态色** MUST 取 `shared/styles/tokens.css` 已登记的令牌（`--c-*` / `--app-status-*` / `--ink` / `--paper` / `--app-bg-*` / `--app-text-*`），MUST NOT 直写字面量。**文本字号** MUST 取 `--app-size-*` 刻度且 MUST NOT 低于 **14px**（图形/展示级字号例外见 `frontend/AGENTS.md` 硬性规范 §1.14）。刻度现为 **14 / 16 / 18 / 20 / 24**，其中 14 档（`--app-size-14`）专供小标签与次级元信息，正文 MUST NOT 降档到 14。下限判定 MUST 同时覆盖 CSS 的 `font-size` 声明与 SVG 文本的 `font-size` 属性。Element Plus 默认调色板（如 `#409eff`）MUST NOT 被当作模块色。**画布绘制色**（ECharts 系列色 / canvas 绘制色，同既有 ECharts 例外）与**数据编码型分类色板**（分类标签色）MAY 保留字面色相；其中分类色板每个色相 MUST 在该文件的具名局部自定义属性中声明一次，SHALL NOT 在规则里重复散落同一字面量。

#### Scenario: Semantic and state colors come from tokens

- **WHEN** 静态检索模块样式中危险 / 成功 / 通过 / 失败 / hover 态等语义色的字面量
- **THEN** 这些位置引用 `--app-status-*` 等令牌，不再出现字面量（canvas 绘制色与图表系列色除外，见需求正文例外）

#### Scenario: Element Plus default palette is not used as a module color

- **WHEN** 检索模块样式中的 Element Plus 默认色（`#409eff` / `#67c23a` / `#f56c6c` / `#e6a23c`）
- **THEN** 命中为 0，改用该模块的 `--c-*` 模块色或 `--app-status-*` 状态色

#### Scenario: Text size respects the 12px floor

- **WHEN** 静态检索模块样式中 `font-size` 的 px 字面量，以及模块 `.vue` 模板里的 `font-size="<数字>"` 属性
- **THEN** 不存在低于 **14px** 的文本字号（下限由 12px 抬到 16、本轮再落到 14），其余字面量仅限图形 / 展示级例外
- **AND** 14px 只允许出现在小标签 / 次级元信息上；正文与表格单元格 MUST NOT 用 14px
- **AND** SVG 文本同样计入判定：`dashboard/components/PartNumber.vue` 的编号改由 CSS 声明 `var(--app-size-xs)`，模板不再出现 `font-size` 属性

#### Scenario: 14px step is addressable by a token

- **WHEN** 检查 `tokens.css` 的字号刻度
- **THEN** 存在 `--font-size-14: 14px` 与别名 `--app-size-14: var(--font-size-14)`，与 `--font-size-18` / `--app-size-18` 同构
- **AND** 模块样式使用 14px 时 MUST 以 `var(--app-size-14)` 引用，不得书写 `14px` 字面量

#### Scenario: Literal values registered as tokens are replaced by the token

- **WHEN** 某处字面量色值与 `tokens.css` 已登记令牌的值等价
- **THEN** 该处 MUST 改为引用令牌，命中为 0

#### Scenario: Categorical palettes are declared once

- **WHEN** 检查数据编码型分类色板的使用方式（`case-manager` 的 7 色测试类型标签）
- **THEN** 每个色相只在具名局部自定义属性中声明一次，消费规则里不再出现裸字面量
- **AND** 色相与分类语义保持不变（不压缩为状态色）
