## REMOVED Requirements

### Requirement: 全站 UI 字体由本地官方原版 HarmonyOS Sans SC 承载

**Reason**: 需求方指定默认字体改为手写体栈（拉丁 `乐米小奶泡体` + 中文 `乐米拾光手札体`），鸿蒙黑体不再作为首选族，只保留在回退链里兜底。该需求首句「`--font-body` MUST 首选 `HarmonyOS Sans SC`」与新默认正面冲突，无法靠修改措辞共存。

**Migration**: 由新增的「默认 UI 字体为手写体栈，鸿蒙黑体作回退与兜底」承接：字体文件、官方原始 TTF、`python -m utils.fetch_fonts` 取用策略、断网回退与「缺失不阻断构建」全部原样保留，只把首选族换成手写体栈；品牌字 `Ziku FeiYang` 与 48px 展示档不受影响。

## ADDED Requirements

### Requirement: 默认 UI 字体为手写体栈，鸿蒙黑体作回退与兜底

`shared/styles/tokens.css` 的 `--font-body` MUST 以手写体栈为首选：首族 `TaskPilotNaipao`（乐米小奶泡体，`unicode-range` 限定拉丁与符号区）、次族 `TaskPilotChinese`（乐米拾光手札体，中文）。回退链 MUST 依序为 `HarmonyOS Sans SC` → `PingFang SC` → `Noto Sans SC` → `Microsoft YaHei` → `system-ui`，手写体缺字或文件未就位时由鸿蒙接管，MUST NOT 报错。

`--font-card` 与 `--font-card-title` MUST 是 `var(--font-body)` 的别名；`--font-card-number` MUST 在手写体栈前多加 `TaskPilotLatin`（Cabin Sketch），供卡片大数字使用。`--font-brand` MUST 继续以 `Ziku FeiYang` 为首族。

手写体只有 400 真字重，`body` MUST 声明 `font-synthesis: weight`，各边界 MUST NOT 再单独声明 `font-synthesis: none`，避免同一支字体在不同页面粗细不一致。

鸿蒙策略 MUST 保留：`frontend/public/fonts/harmonyos-sans/` 的三个官方原始 TTF、对应 `@font-face`、`python -m utils.fetch_fonts` 的幂等取用，以及缺字时不阻断构建与启动的行为。

#### Scenario: 全站默认文字由手写体栈渲染

- **WHEN** 打开登录页、`/dashboard`、`/tasks`，读取 `body` 与 `.wb-shell` 的计算 `font-family`
- **THEN** 首族为 `TaskPilotNaipao`、次族为 `TaskPilotChinese`
- **AND** 后续回退链含 `HarmonyOS Sans SC`

#### Scenario: 手写体缺字时由鸿蒙兜底

- **WHEN** 页面出现手写体未覆盖的字符，或手写体文件未就位
- **THEN** 计算 `font-family` 不变，缺字由 `HarmonyOS Sans SC` 渲染
- **AND** 页面不报错、不白屏

#### Scenario: 鸿蒙资产与取用策略不变

- **WHEN** 检查 `frontend/public/fonts/harmonyos-sans/` 并执行 `python -m utils.fetch_fonts`
- **THEN** 三个官方原始 TTF 仍在、`@font-face` 仍在，取用幂等且失败只打印提示、不阻断构建

#### Scenario: 品牌字不受影响

- **WHEN** 检查侧栏品牌、页头标题与登录页 Hero 标题的计算 `font-family`
- **THEN** 首族仍为 `Ziku FeiYang`，缺字时回落到鸿蒙

#### Scenario: 字重口径全局一致

- **WHEN** 在 `/tasks`、`/dashboard`、卡片与侧栏上读取任一 700 / 800 文本节点的 `font-synthesis`
- **THEN** 计算值均为 `weight`，不存在被局部改成 `none` 的作用域

### Requirement: 字号刻度为三档（正文 20 / 标题 24 / 小标签 16）

`shared/styles/tokens.css` 的字号刻度 MUST 表达三档排版：**正文 20px**（`--font-size-sm`，`body` 默认字号且字重 700）、**标题 24px**（`--font-size-xl`，页面标题；`--font-size-lg` 为 20px 的段落标题）、**状态与小标签 16px**（`--font-size-xs`，状态胶囊、注释、时间戳、表头、按钮文字；`--font-size-md` 同为 16px，用于卡片标题、表单标签与子级导航）。数字与展示级档位 `2xl` 32px、`42` 42px、`3xl` 48px MUST 保留。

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

#### Scenario: 字号下限抬到 16px

- **WHEN** 静态检索样式文件中的 `font-size` px 字面量与 SVG 文本的 `font-size` 属性
- **THEN** 不存在低于 16px 的文本字号，除已登记的图形 / 展示级例外

## MODIFIED Requirements

### Requirement: Module styles consume registered design tokens

模块样式（`modules/**/*.vue` 的 `<style>` 与 `modules/**/*.css`）中的**语义色与状态色** MUST 取 `shared/styles/tokens.css` 已登记的令牌（`--c-*` / `--app-status-*` / `--ink` / `--paper` / `--app-bg-*` / `--app-text-*`），MUST NOT 直写字面量。**文本字号** MUST 取 `--app-size-*` 刻度且 MUST NOT 低于 16px（图形/展示级字号例外见 `frontend/AGENTS.md` 硬性规范 §1.14）。下限判定 MUST 同时覆盖 CSS 的 `font-size` 声明与 SVG 文本的 `font-size` 属性。Element Plus 默认调色板（如 `#409eff`）MUST NOT 被当作模块色。**画布绘制色**（ECharts 系列色 / canvas 绘制色，同既有 ECharts 例外）与**数据编码型分类色板**（分类标签色）MAY 保留字面色相；其中分类色板每个色相 MUST 在该文件的具名局部自定义属性中声明一次，SHALL NOT 在规则里重复散落同一字面量。

#### Scenario: Semantic and state colors come from tokens

- **WHEN** 静态检索模块样式中危险 / 成功 / 通过 / 失败 / hover 态等语义色的字面量
- **THEN** 这些位置引用 `--app-status-*` 等令牌，不再出现字面量（canvas 绘制色与图表系列色除外，见需求正文例外）

#### Scenario: Element Plus default palette is not used as a module color

- **WHEN** 检索模块样式中的 Element Plus 默认色（`#409eff` / `#67c23a` / `#f56c6c` / `#e6a23c`）
- **THEN** 命中为 0，改用该模块的 `--c-*` 模块色或 `--app-status-*` 状态色

#### Scenario: Text size respects the 12px floor

- **WHEN** 静态检索模块样式中 `font-size` 的 px 字面量，以及模块 `.vue` 模板里的 `font-size="<数字>"` 属性
- **THEN** 不存在低于 16px 的文本字号（下限已由 12px 抬到 16px），其余字面量仅限图形 / 展示级例外
- **AND** SVG 文本同样计入判定：`dashboard/components/PartNumber.vue` 的编号改由 CSS 声明 `var(--app-size-xs)`，模板不再出现 `font-size` 属性

#### Scenario: Literal values registered as tokens are replaced by the token

- **WHEN** 某处字面量色值与 `tokens.css` 已登记令牌的值等价
- **THEN** 该处 MUST 改为引用令牌，命中为 0

#### Scenario: Categorical palettes are declared once

- **WHEN** 检查数据编码型分类色板的使用方式（`case-manager` 的 7 色测试类型标签）
- **THEN** 每个色相只在具名局部自定义属性中声明一次，消费规则里不再出现裸字面量
- **AND** 色相与分类语义保持不变（不压缩为状态色）

### Requirement: Element Plus text sizes follow the platform scale

`shared/styles/tokens.css` MUST 把 Element Plus 的 `--el-font-size-*` 映射到 `--app-size-*` 刻度，映射 MUST 只写 `var(...)`，MUST NOT 让 EP 出厂值（14 / 13 / 12px）绕过平台刻度。调整字号刻度时，EP 组件（表格正文、分页、小号控件）MUST 随之变化，不得只改一半。

#### Scenario: Every EP size variable maps to a platform step

- **WHEN** 检查 `tokens.css` 中 `--el-font-size-*` 的声明
- **THEN** 六个变量都指向 `--app-size-*`，取值如下

| EP 变量 | 映射 | 生效值 |
|---|---|---|
| `--el-font-size-extra-large` | `var(--app-size-xl)` | 24px |
| `--el-font-size-large` | `var(--app-size-lg)` | 20px |
| `--el-font-size-medium` | `var(--app-size-sm)` | 20px |
| `--el-font-size-base` | `var(--app-size-sm)` | 20px |
| `--el-font-size-small` | `var(--app-size-xs)` | 16px |
| `--el-font-size-extra-small` | `var(--app-size-xs)` | 16px |

#### Scenario: Table body follows the platform body size

- **WHEN** 打开 `/tasks` 读取表格正文单元格的计算字号
- **THEN** 为 20px（`--app-size-sm`），MUST NOT 停在 14px 或 Element Plus 出厂值

#### Scenario: No EP factory size leaks

- **WHEN** 在 `/tasks` 与 `/dashboard` 上遍历可见文本节点读取计算字号
- **THEN** 出现的字号集合是 `--app-size-*` 刻度的子集（图形 / 展示级例外除外）
- **AND** 不出现 13px 与 13.33px
