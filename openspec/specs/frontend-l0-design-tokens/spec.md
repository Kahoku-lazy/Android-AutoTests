# frontend-l0-design-tokens Specification

## Purpose
约定模块样式里的语义色、状态色与文本字号取自已登记的设计令牌，不再把 Element Plus 默认调色板或等价字面色当作模块色；分类色板的每个色相只声明一次。

## Requirements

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

### Requirement: Every color a module consumes has a registry location

模块样式（`modules/**/*.vue` 的 `<style>`、`modules/**/*.css`）中出现的每个色值 MUST 有登记处：或为 `shared/styles/tokens.css` 的全局令牌，或为承载消费元素的作用域内具名自定义属性。消费规则 MUST NOT 出现未登记的裸字面量。**画布绘制色**（ECharts / canvas）MAY 保留字面量，但 MUST 集中在该模块的图表色表（如 `constants.ts`）中声明，SHALL NOT 散落在组件样式或模板内联样式里。模块 MUST NOT 借用其它模块的私有令牌家族。

#### Scenario: Module-private palette is declared at its consumer scope

- **WHEN** 某模块需要一组仅本模块使用的色值（如 `case-manager` 的 7 色测试类型标签）
- **THEN** 每个色值在同一组件根类或消费元素自身的具名自定义属性中声明一次
- **AND** 消费规则只引用变量，不再出现裸字面量

#### Scenario: Chart and canvas colors are centralized

- **WHEN** 检查图表系列色与 canvas 绘制色
- **THEN** 它们集中在该模块的图表色表常量中（如 `report-generator/constants.ts` 的 `CHART_COLORS`）
- **AND** 组件样式与模板内联样式不再各自写字面量

#### Scenario: Cross-module token borrowing is removed

- **WHEN** 检索模块样式引用其它模块的私有家族令牌（如 `device-pool` 使用 `var(--ai-*)`）
- **THEN** 命中为 0，改用全局令牌（本轮改为 `--app-bg-subtle`）

#### Scenario: Deprecated aliases and the legacy family are retired

- **WHEN** 检索 `@deprecated` 别名（`--app-ink` / `--app-ink-muted` / `--app-green` / `--app-blue` / `--app-accent-*`）与 `--doodle-*` 家族
- **THEN** 两者的声明与用法均归零，已映射到现役令牌

### Requirement: Module token families are scoped to the module root

模块私有令牌家族 MUST NOT 声明在 `:root`；MUST 声明在该模块页面根类的作用域内（如 `.ai-workbench`、`.case-workbench`）。仅当消费点确实会被 Teleport 到 `body`【如显式 `append-to-body` 的弹层】时，MAY 退化为全局声明，且 MUST 在声明处注释说明原因。

#### Scenario: Root scope carries no module-private variables

- **WHEN** 检索 `tokens.css` 的 `:root` 块内的模块前缀变量（`--ai-*` / `--case-*`）
- **THEN** 命中为 0，家族已迁入对应模块作用域（`.ai-workbench` / `.case-workbench`）
- **AND** 模块作用域块内可见完整家族声明

#### Scenario: Scoped family still reaches in-place overlays

- **WHEN** 模块内的 `el-dialog` / `el-drawer` 使用该家族令牌
- **THEN** 因 EP 默认不 Teleport（`appendToBody` 默认 false）弹层原地渲染，作用域变量仍可达
- **AND** 若某弹层显式开启 Teleport，则按需求正文的逃逸口处理并在声明处注释

### Requirement: 主 token 是颜色与规格的唯一登记处

共享层 SHALL 以 `visual-materials.css` 作为颜色与规格数据的唯一登记处：颜色以六段公式命名，长度/行高/时长/层级/字重/字体族按值命名。`tokens.css` SHALL 只做语义与组件映射（`--app-*` / `--comp-*` / `--c-*` / `--el-*`），其值 MUST 引用素材库原子。模块令牌文件 `shared/styles/tokens/{module}.css` 与 `tokens/sidebar.css` SHALL 只做模块/侧栏用途映射，MUST NOT 重复登记原始数据。

#### Scenario: 新增色值先登记原子

- **WHEN** 任一模块或组件需要一个尚不存在的色值
- **THEN** 该色值 MUST 先按六段公式登记于素材库
- **AND** 消费处 MUST 以 `var()` 引用该原子

#### Scenario: 同值不重复声明

- **WHEN** 对素材库运行静态校验
- **THEN** 同一色值的字面量 MUST 只出现一次
- **AND** 同一长度的数值 MUST 只对应一个 `--px-*` 原子

#### Scenario: 门禁拦截白名单外的字面量

- **WHEN** 任一不在素材库内的文件写入颜色或 px 字面量
- **THEN** 样式门禁 MUST 以非 0 退出，并指出该声明与所在文件行号

### Requirement: 主 token 命名只描述颜色与规格
主 token 的颜色、排版、基础量三档声明名 MUST 仅由颜色或规格构成，SHALL NOT 含使用场景名或模块名；模块用途 MUST 在模块层以 `var()` 组合表达。

#### Scenario: 新增原子命名合法性
- **WHEN** 对主 token 运行静态校验
- **THEN** 任何新增原子名 MUST 遵循颜色（`--color-<色相>-<明度>`）或规格（`--font*` / `--space-*` / `--radius-*` / `--shadow-*` / `--duration-*` / `--ease` / `--size-*`）命名，且 MUST NOT 含模块前缀（`--ai-` / `--case-` / `--rg-` / `--di-` / `--wf-` / `--views-`）

#### Scenario: 场景语义留在模块层
- **WHEN** 某模块需要「标签底色」这类场景语义
- **THEN** 该语义 MUST 声明在模块层并取值于主 token 原子，SHALL NOT 在主 token 中新增场景名声明

### Requirement: 通用组件配色独立成档
共享层 SHALL 为跨模块复用的通用组件提供配色档，声明名 MUST 采用 `--comp-<组件>-<场景>` 形式，且 SHALL NOT 含模块名。

#### Scenario: 通用组件令牌落档
- **WHEN** `shared/components/**` 中的组件需要模块无关的场景配色
- **THEN** 该配色 MUST 以 `--comp-<组件>-<场景>` 声明，其值 MUST 引用颜色原子

### Requirement: Element Plus 覆盖引用主 token 原子

主题对 Element Plus 变量的覆盖 MUST 引用素材库原子或其语义别名，SHALL NOT 直接书写字面量色值。

#### Scenario: EP 覆盖不再直写字面量

- **WHEN** 静态校验扫描主题文件的 `--el-*` 声明
- **THEN** 其值 MUST 全部为 `var()` 引用，字面量命中 MUST 为 0

### Requirement: 模块令牌按模块落文件

每个拥有模块级参数的模块 SHALL 在 `shared/styles/tokens/` 下提供 `{module}.css`，其内容 SHALL **只覆盖与平台取值不同的参数**；与平台同值的参数 MUST NOT 在模块文件中重复声明，由平台令牌继承。`modules/**` 目录内 MUST NOT 存在任何含有真值的令牌声明；只允许值全部为 `var()` 的局部传参槽（如 `--sp-color`）。

#### Scenario: 模块级令牌的落点

- **WHEN** 某模块需要一个与平台不同的颜色或尺寸
- **THEN** 该声明 MUST 位于 `shared/styles/tokens/{module}.css`，作用域为该模块页根类
- **AND** MUST NOT 出现在 `modules/{module}/` 下的任何文件

#### Scenario: 模块目录零真值

- **WHEN** 静态校验扫描 `modules/**`
- **THEN** 值中含颜色/尺寸字面量的自定义属性声明命中数为 `0`
- **AND** 仅允许值为 `var()` 的局部传参槽存在

#### Scenario: 同值不重复声明

- **WHEN** 扫描任一 `shared/styles/tokens/{module}.css` 中与平台同名的声明
- **THEN** 每条声明解析出的值 MUST 与平台同名令牌不同，同值命中数为 `0`
- **AND** 无差异的模块 MUST NOT 保留空壳文件

#### Scenario: 迁移后共享层无模块令牌

- **WHEN** 静态校验扫描 `shared/styles/tokens.css` 与 `shared/styles/tokens/**`
- **THEN** 其中 MUST NOT 存在 `--ai-*` / `--case-*` 等**模块前缀家族**声明（本变更取消模块命名空间，改用同名覆盖）
- **AND** 模块文件内的声明名 MUST 全部是平台已有的同名自定义属性或该模块自有的组件令牌

### Requirement: 模块令牌作用域保持在模块页面根类
模块令牌 SHALL 声明在该模块页面根类的作用域内，以模块页面根类为选择器；SHALL NOT 提升为 `:root` 全局声明。

#### Scenario: 作用域不因文件迁移而改变
- **WHEN** 模块令牌从共享文件迁至模块文件
- **THEN** 其选择器 MUST 保持为原模块页面根类（如 `.ai-workbench`），MUST NOT 改为 `:root`

#### Scenario: Teleport 目标的例外
- **WHEN** 某模块的浮层显式 Teleport 到 `body`
- **THEN** 该浮层所需令牌 MUST 声明在被传送元素自身根类上，并在声明处注释原因

### Requirement: 无引用样式文件不得留在源码树
源码树 SHALL NOT 保留没有任何引用的样式文件（既无路径引用、也无变量消费）。识别出的死样式文件 MUST 移出源码树或删除，并记录恢复方式。

#### Scenario: 死样式文件的处置
- **WHEN** 某样式文件在全仓既无 `@import` / `src` 路径引用，其声明的自定义属性也无任何消费方
- **THEN** 该文件 MUST 移出 `frontend/src`（或删除），且处置方式 MUST 可恢复

### Requirement: 共享样式目录命名唯一
跨模块共享样式 SHALL 只位于 `shared/styles/` 与 `shared/components/`；其它目录 SHALL NOT 复用 `shared` 这一级命名空间。

#### Scenario: 视图层局部样式不占用 shared 命名
- **WHEN** 视图层需要归集自身的局部样式
- **THEN** 其目录 MUST NOT 命名为 `shared`（如改为 `views/styles/`），避免与平台 `shared/` 混淆

#### Scenario: 目录改名后引用同步
- **WHEN** 归集目录改名
- **THEN** 所有引用该目录的 `@import` / `src` 路径 MUST 同步更新，且旧路径命中 MUST 为 0

### Requirement: 非样式表载体按边界溯源令牌
位于 `<style>` 块之外的外观值引用（模板内联 `style`、SVG 元素属性、组件 prop、脚本字符串）SHALL 按调用点所在边界引用令牌：模块内 MUST 引用该模块 T1 场景令牌，共享层 MUST 引用 T0 主 token 原子或通用组件令牌。

**例外（跨模块通用值）**：状态色（`--app-status-*` / `--app-error` 等）、文本层级（`--app-text-*`）、字号（`--app-size-*`）、基础量（`--app-space-*` 等）与模块色（`--c-*`）是跨模块通用的语义与刻度，任何边界 MAY 直取 T0，MUST NOT 为每个模块再包一层同名场景令牌。

#### Scenario: 模块内载体引用本模块令牌
- **WHEN** `modules/<模块>/**` 或 `views/**` 中的模板属性或脚本字符串需要一个**模块专属**外观值（如本模块的场景底色、连接指示色）
- **THEN** 它 MUST 引用该边界的 T1 令牌；若 T1 无对应场景 MUST 先新增（其值引用 T0），SHALL NOT 直接引用其它模块的 T1

#### Scenario: 通用语义与刻度直取 T0
- **WHEN** 模块内载体需要的是跨模块通用的状态色 / 文本层级 / 字号 / 基础量 / 模块色
- **THEN** 它 MAY 直接引用 T0 的对应令牌（含 `--app-*` / `--c-*` 兼容别名），MUST NOT 在模块内新增仅作同值转写的场景令牌（如 `--ai-alias-danger-text: var(--color-red-40)`）

#### Scenario: 共享层载体引用主 token
- **WHEN** `shared/**` 中的组件（如 `AppCard` / `PaperDoodles`）需要一个外观值
- **THEN** 它 MUST 引用 T0 颜色原子或 `--comp-*` 通用组件令牌，SHALL NOT 引用任何模块 T1

### Requirement: 脚本侧令牌字符串不得携带字面量兜底
脚本中作为字符串传递的令牌引用 MUST NOT 包含字面量兜底（`var(--x, #色值)`）；被引用令牌 MUST 在主 token 或本模块令牌中存在。

#### Scenario: 去掉兜底字面量
- **WHEN** 脚本或模板中出现 `var(--<令牌>, <字面量色值>)`
- **THEN** 该字面量兜底 MUST 被移除（前提：被引用令牌已存在），静态校验命中 MUST 为 0

### Requirement: 颜色原子以调色板为准且只降不增

素材库的颜色原子 SHALL 收敛为一套经感知聚类确定的调色板：每个原子 MUST 属于该调色板，原子总数 MUST NOT 超过登记上限，命名 MUST 命中六段公式，SHALL NOT 再出现序号兜底名。调色板之外的色值 MUST NOT 进入素材库。

#### Scenario: 新颜色需求先复用调色板

- **WHEN** 开发需要一个新的颜色或透明度
- **THEN** MUST 先复用调色板内最接近的原子；确需新增 MUST 先修订调色板并同步上限

#### Scenario: 门禁拦截调色板外原子

- **WHEN** 静态校验扫描素材库
- **THEN** 颜色原子总数 MUST ≤ 登记上限、每个原子名 MUST 命中六段公式
- **AND** 任一不合规命中即 exit 非 0

### Requirement: 阴影规格扁平且不含模糊投影

前端样式中的阴影（`box-shadow` / `text-shadow`，**含经自定义属性间接声明**的阴影值）MUST 采用扁平硬偏移形式：模糊半径（长度序列的第三个值）MUST 为 `0`。系统 SHALL NOT 使用带模糊半径的投影表达层次或"悬浮感"，也 SHALL NOT 使用外发光（形如 `0 0 <blur>`）作为强调手段。阴影的偏移量与色源 SHOULD 取 `tokens.css` 已登记的 `--app-shadow-*` / `--comp-*-shadow*` 令牌；模块确需自定义色源时，该色源仍 MUST 是已登记的颜色原子或引用它的局部自定义属性。

#### Scenario: No blurred shadow remains in the source tree

- **WHEN** 静态检索 `frontend/src` 下全部 `.vue` / `.css` 的阴影声明（包括自定义属性值内嵌的阴影）并解析其模糊半径
- **THEN** 模糊半径大于 `0` 的命中数为 `0`

#### Scenario: Floating surfaces use flat hard shadow

- **WHEN** 打开仍存在的等价页面
- **THEN** 这些表面的阴影为零模糊硬偏移（无光晕、无渐变过渡的柔影）
- **AND** 浮层仍与下层纸面可区分（描边或硬偏移影至少其一可见）

#### Scenario: Indirectly declared shadows obey the same rule

- **WHEN** 某组件通过自定义属性（例如 `--avatar-shadow`）间接声明阴影并在消费处使用 `box-shadow: var(--avatar-shadow)`
- **THEN** 该自定义属性的值同样满足零模糊约束
- **AND** 收敛后不保留零消费方的阴影自定义属性

### Requirement: Element Plus 原子被覆盖到主题内且交互文本可读

应用使用的 Element Plus 原子 MUST 由主题覆盖到 Doodle Craft 语言内：其几何 MUST NOT 回落到 EP 默认几何，其配色 MUST NOT 回落到 EP 默认调色板。交互文本（按钮文字、分段控件选中态、表单校验提示、错误面文字）与自身背景的计算对比度 MUST 不低于 **4.5:1**。EP 变量覆盖 MUST 引用主 token 原子（沿用「Element Plus 覆盖引用主 token 原子」）。

#### Scenario: Danger buttons are readable in both solid and plain variants

- **WHEN** 在浏览器测量 `type="danger"` 与 `type="danger" plain` 按钮的文字色与背景色并计算对比度
- **THEN** 两者的对比度均不低于 `4.5:1`
- **AND** 不再出现"白字压浅桃底"或"浅桃字压近白底"的组合

#### Scenario: Form validation error text is readable

- **WHEN** 触发表单校验失败并测量错误提示文字与其背景
- **THEN** 错误文字取自已登记的深红令牌，对比度不低于 `4.5:1`

#### Scenario: Segmented control keeps doodle geometry and a readable active state

- **WHEN** 打开仍存在的等价页面
- **THEN** 每个分段的计算圆角非零且取自已登记的 `--app-radius-*`，不因 EP 变量的多值组合而在 computed-value 阶段失效回落到 0
- **AND** 选中态文字与选中底色的对比度不低于 `4.5:1`，且与项目其他分段控件（`AppTabs`）同口径

#### Scenario: Skeleton and fill surfaces stay on the warm paper

- **WHEN** 渲染 `el-skeleton` 或任何使用 `--el-fill-color` 的占位与浅底
- **THEN** 其计算底色取自已登记的暖色族令牌
- **AND** 不再出现 EP 默认的冷灰 `#f0f2f5`

#### Scenario: Switch uses themed geometry and on/off colors

- **WHEN** 渲染 `el-switch`
- **THEN** 其轨道圆角取自已登记的 `--app-radius-*`
- **AND** 开态底色取自成功色令牌、关态底色取自离线灰令牌

#### Scenario: Error surfaces use the registered red family

- **WHEN** 渲染 `el-alert type="error"` 或 `el-message--error`
- **THEN** 其配色取自 `tokens.css` 已登记的红色原子，`--el-color-error*` 不再是 EP 默认的 `#f56c6c` / `#fef0f0`

#### Scenario: EP overrides still carry no literals

- **WHEN** 静态校验扫描主题文件的 `--el-*` 声明（对应 `npm run lint:styles`）
- **THEN** 其值 MUST 全部为 `var()` 引用，字面量命中为 `0`

### Requirement: 共享皮肤不依赖模块作用域令牌

共享样式（`shared/styles/**` 及 `shared/components/**` 内的样式）SHALL NOT 消费模块作用域令牌（即声明在 `.ai-workbench` / `.case-workbench` 等模块页面根类内的令牌）。共享皮肤在多个模块的页根上同时生效，消费模块令牌会使其在未声明该令牌的页根上**静默失效**，造成同一共享组件跨模块外观不一致。共享皮肤所需的外观值 MUST 取自 T0 主 token 或声明在 `:root` 上的共享组件令牌（`--comp-*`）。模块令牌文件内 SHALL NOT 重复声明同一令牌。

#### Scenario: Workbench shell does not consume module tokens

- **WHEN** 检查 `shared/styles/workbench-theme.css` 对 `.wb-shell` 的声明
- **THEN** 其 `font-family` / `color` 取自 `--app-font` / `--ink` 等共享或主 token
- **AND** 不再出现只声明在单个模块页根内的 `--ac-font` / `--ac-ink` 一类令牌

#### Scenario: Shared card pin shadow resolves in every module

- **WHEN** 在 dashboard、report-generator 或 ai-assistant 的任一页面上渲染 `AppCard` 的图钉（`.ac-card__pin`）
- **THEN** 该图钉的计算 `box-shadow` 非 `none`，且色源取自 `:root` 上的共享组件令牌
- **AND** 不再出现同一共享组件在不同模块间硬阴影有无不一致的差异

#### Scenario: Module token is declared once

<!-- 场景名沿自变更前：--ac-accent 的唯一声明处 modules/workflow/tokens.css 已随页面流模块删除，本场景改为守住「零残留声明」 -->

- **WHEN** 检索 `--ac-accent` 的声明
- **THEN** 命中数为 `0`（原唯一声明处 `modules/workflow/tokens.css` 已随模块删除）
- **AND** 不存在任何模块令牌文件重复声明同一令牌的情况

#### Scenario: Zero-consumer tokens left by the fix are removed

- **WHEN** 检索 `--ac-font` / `--ac-ink` / `--ac-pin-shadow`
- **THEN** 三者的声明与消费命中数均为 `0`

### Requirement: 可见盒子的圆角取自不对称规格令牌

前端样式中**可见盒子**的圆角 MUST 取自 `tokens.css` 已登记的不对称规格令牌（`--app-radius-sm` / `--app-radius-md` / `--app-radius-lg` / `--app-radius-pill` / `--app-radius-table`，或其原子 `--radius-*`）。系统 SHALL NOT 在可见盒子上书写对称字面量（如 `999px` / `8px` / `12px`），也 SHALL NOT 书写与已登记令牌**等价**的多值展开形式（如 `4px 8px 4px 8px`）。登记例外：真实圆形的 `50%`、已登记 2px 纸角（`--comp-note-radius` / `--comp-sheet-radius` 分量）、`1px` / `3px` / `5px` 一类图形量、`0` 重置、方向性几何（如 `0 3px 3px 0`），以及登录页已登记的独立视觉。

#### Scenario: No equivalent multi-value expansion remains

- **WHEN** 静态检索 `frontend/src` 的 `border-radius` 字面量
- **THEN** 不再出现 `4px 8px 4px 8px` / `6px 10px 6px 10px` / `3px 6px 3px 6px` / `2px 6px 2px 4px`
- **AND** 这些位置引用对应的已登记令牌

#### Scenario: Pill shapes use the registered pill token

- **WHEN** 检索 `border-radius` 的 `999px`
- **THEN** 命中数为 `0`
- **AND** 原胶囊位置引用 `var(--app-radius-pill)`

#### Scenario: Visible boxes are asymmetric

- **WHEN** 逐项检查改动后的可见盒子计算圆角
- **THEN** 其四角不完全相等（不对称几何），或属于登记例外（`50%` / 2px 纸角 / 图形量 / 登录页）
- **AND** `--app-radius-pill` 的引用数由 0 变为正数

### Requirement: Stacking order comes from registered tokens

前端样式的 `z-index` SHOULD 取自 `tokens.css` 已登记的层叠令牌（`--z-*`）。系统 SHALL NOT 保留**悬空**的层叠令牌引用（引用了未声明的 `--z-*` / 模块 `--*-z-*` 令牌），因为该引用会在 computed-value 阶段失效并回落 `auto`，使层叠静默失效。单例值（未纳入档位的一次性层叠）MAY 保留字面量，但 MUST 在 `tokens.css` 的层叠令牌段登记其用途。

#### Scenario: No dangling stacking token remains

- **WHEN** 静态检索全仓 `.vue` / `.css` 的 `z-index` 声明与其引用的自定义属性
- **THEN** 每个被引用的层叠令牌都能在 `:root` 或对应模块 tokens.css 中找到声明
- **AND** `--case-z-context` 等此前悬空的令牌已声明且解析为预期层叠值

#### Scenario: Registered tiers match their previous literals

- **WHEN** 对比改动前后同值位置的 `z-index` 计算值
- **THEN** 取令牌的声明与其原字面量数值**逐一相同**
- **AND** 未纳入档位的单例值未被改动

#### Scenario: Module stacking tokens resolve inside their module

- **WHEN** 在 `case-manager` 的页面内渲染其上下文菜单
- **THEN** 该菜单的计算 `z-index` 为 `80`（不再为 `auto`）
- **AND** 与 `element-locator` 同类浮层的层级一致

### Requirement: 样式引用完整性门禁覆盖全部样式载体

引用完整性检查 SHALL 覆盖 `.css` 文件全文与 `.vue` 的 `<style>` 块，MUST NOT 因文件类型或样式块而豁免扫描。运行时注入的自定义属性名（`:style="{ '--x': v }"`、`style="--x: v"`）SHALL 按边界汇集后参与判定，以覆盖注入点与消费点分处同目录不同文件（如组件与它的 `X.style.css`）的情形。

#### Scenario: 样式表中的悬空引用被拦截

- **WHEN** `.css` 文件或 `.vue` 的 `<style>` 块引用了一个全仓无声明、且非运行时注入的令牌
- **THEN** 门禁 SHALL 以非零退出码阻断并报出文件与行号

#### Scenario: 样式表引用未声明的模块令牌被拦截

- **WHEN** 某边界的 `.css` 引用了仅声明于其他边界的模块令牌
- **THEN** 门禁 SHALL 判定为跨边界借用并阻断

#### Scenario: 组件与其同目录样式表之间的注入不被误判

- **WHEN** 某边界内的 `.vue` 通过 `:style` 注入自定义属性名，同边界的 `.css`（如 `X.style.css`）消费该名字
- **THEN** 该引用 SHALL 视为可解析，不产生悬空或跨边界告警

### Requirement: 几何尺度由门禁持续校验且只降不增

阴影模糊半径、圆角字面量与动效时长 SHALL 由门禁持续校验。`box-shadow` 的模糊半径 MUST 为 0；`border-radius` MUST 取自 `--app-radius-*`/`--radius-*`、图形量白名单或已登记的独立造型，等价四值展开（`A B A B`）MUST NOT 保留；`transition`/`animation` 简写中的时长 MUST 取自 `--app-duration-*`（已登记的循环装饰动画除外）。画布侧驼峰 `fontSize` 与已登记的图形量字面量 SHALL 以只降不增的上限保留。

#### Scenario: 模糊阴影被拦截

- **WHEN** 源码中出现模糊半径非 0 的 `box-shadow`
- **THEN** 门禁 SHALL 以非零退出码阻断

#### Scenario: 未登记圆角字面量被拦截

- **WHEN** 源码中出现既非令牌、又不在登记清单内的 `border-radius` 字面量
- **THEN** 门禁 SHALL 以非零退出码阻断

#### Scenario: 等价四值圆角被拦截

- **WHEN** `border-radius` 写成 `A B A B` 且与两值写法渲染完全等价
- **THEN** 门禁 SHALL 判定为冗余写法并阻断

#### Scenario: 刻度外动效时长被拦截

- **WHEN** `transition` 或 `animation` 简写中出现非 `var(--app-duration-*)` 的裸时长
- **THEN** 门禁 SHALL 以非零退出码阻断

#### Scenario: 画布字号存量只降不增

- **WHEN** ECharts / VueFlow 配置中的驼峰 `fontSize` 数量超过已登记上限
- **THEN** 门禁 SHALL 阻断

### Requirement: 字号刻度登记 48px 品牌展示档
`shared/styles/tokens.css` 的字号刻度 SHALL 在既有 6 档之外登记一档 48px 品牌展示级文本字号：T0 原子 `--font-size-3xl: 48px`，并 SHALL 提供等价别名 `--app-size-3xl`。该档 MUST 仅用于首屏品牌展示级文本（当前唯一消费点为登录页 Hero 标题），SHALL NOT 取代现有 6 档 UI 文本刻度。

#### Scenario: 48px 档以规格原子登记并提供别名
- **WHEN** 检索 `tokens.css` 的排版原子声明
- **THEN** 存在 `--font-size-3xl: 48px`，且别名区存在 `--app-size-3xl: var(--font-size-3xl)`
- **AND** 消费方以 `var()` 引用该档，样式文件中不存在 `font-size: 48px` 这类字面量

#### Scenario: 展示档不扩散到常规 UI 文本
- **WHEN** 检索样式文件中 `--app-size-3xl` 的使用位置
- **THEN** 命中仅出现在登录页 Hero 标题载体

### Requirement: 描边宽度与线型以令牌登记

手绘风格的描边宽度 SHALL 以 T0 规格原子 `--size-stroke-sketch`（2.5px）登记在 `shared/styles/tokens.css`；通用描边宽度 SHALL 以 `--size-stroke-*` 规格刻度登记（1 / 1.5 / 2 / 3 px 与 2.5px 同族）。消费这些宽度的样式 MUST 以 `var()` 引用原子或刻度，SHALL NOT 直写 px 描边字面量。

描边**线型**（`dashed` / `solid`）SHALL 由消费边界以具名令牌自行声明（如登录页的 `--login-line`、侧栏的 `--sidebar-line`），MUST NOT 借用其它边界的组件令牌（`--comp-*`）或模块令牌来决定自身线型。理由是线型是"这个边界要不要留手绘虚线"的决定，由别的边界代为持有会让该决定在别处被改写时静默失效。

#### Scenario: 描边宽度取自已登记的原子

- **WHEN** 静态检索 `frontend/src` 中 `2.5px` 描边宽度字面量，并检查登录页的三处描边（`.hero-cta`、`.login-border` 组合、表单提交按钮）
- **THEN** 这些位置引用 `var(--size-stroke-sketch)`
- **AND** `tokens.css` 中该原子恰好声明一次

#### Scenario: 通用描边宽度走刻度

- **WHEN** 检索 `1px` / `1.5px` / `2px` / `3px` 的描边与 `outline` 宽度字面量
- **THEN** 命中数不超过基线，新增位置 MUST 引用 `var(--size-stroke-*)`
- **AND** 不再出现同一宽度在各模块各写一遍的裸 px

#### Scenario: 线型不跨边界借用

- **WHEN** 检索登录页样式对共享组件线型令牌（`--comp-*`，含已删除的 `--comp-sidebar-dash`）的引用
- **THEN** 命中数为 `0`
- **AND** 登录页线型由声明在 `.login-page` 作用域内的令牌提供

#### Scenario: 门禁保持通过

- **WHEN** 运行 `npm run lint:styles`
- **THEN** 字号下限、token 唯一性与引用完整性、几何尺度四类检查均不新增命中
- **AND** 新增原子名命中 `--size-*` 规格命名，不含模块前缀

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

### Requirement: 令牌真值只存在于 shared/styles 的令牌层

前端样式中所有**颜色、字体、几何、阴影、动效、层级**的原始字面量 SHALL 只出现在 `frontend/src/shared/styles/visual-materials.css`。`shared/styles/tokens.css` 与 `shared/styles/tokens/*.css` 属于令牌层，但只允许 `var()` / `calc()` / `color-mix()` 组合；其余任何样式载体（`modules/**`、`shared/components/**`、`views/**`、`style.css`、组件 `<style>`）MUST 通过 `var()` 引用，MUST NOT 出现上述类别的原始字面量。

令牌层 SHALL 按参数大类完整覆盖：**颜色 / 字体 / 几何 / 阴影 / 动效 / 层级**，覆盖责任在素材库；语义层与模块层只在取值与平台不同时覆盖，MUST NOT 用与平台同值的重复声明充数。

#### Scenario: 消费点不写字面量

- **WHEN** 静态校验扫描 `modules/**`、`shared/components/**`、`views/**` 的样式块
- **THEN** 颜色、间距、尺寸、行高、字距、描边宽度、圆角、阴影、时长、层级字面量命中数不超过已登记基线
- **AND** 所有外观属性值形如 `var(--…)`

#### Scenario: 令牌层外无真值

- **WHEN** 检索全部 `.vue` / `.css` / `.ts` 文件中的 `#` 色值与 px 字面量（素材库除外）
- **THEN** 仅剩已登记例外与基线名单

#### Scenario: 参数大类不缺项

- **WHEN** 打开任一 `tokens/{module}.css` 或 `tokens.css`
- **THEN** 文件内只出现引用素材库的声明
- **AND** 原始数据 MUST NOT 在这些文件中再次出现

### Requirement: 模块令牌以同名真值覆盖自身作用域

`shared/styles/tokens/{module}.css` SHALL 以该模块的**页面根类**为唯一作用域，用**与平台同名**的自定义属性声明该模块的参数差异值；MUST NOT 发明新的命名空间前缀，MUST NOT 声明在 `:root`，MUST NOT 重复声明与平台同值的参数。

消费侧样式 MUST 继续使用平台名（如 `var(--ink)`、`var(--app-space-md)`），SHALL NOT 因本变更改写调用点。

#### Scenario: 同名覆盖生效

- **WHEN** 在 `.ops-workbench` 作用域内打开弹层
- **THEN** 其 `--comp-dialog-radius` 解析为模块令牌声明的 `0`
- **AND** 同一令牌在 `:root` 下解析为平台值

#### Scenario: 同值从平台继承

- **WHEN** 在 `.bug-workbench` 作用域内渲染共享组件 `DoodleBtn`
- **THEN** 该组件解析到的 `--ink` 来自平台 `tokens.css`（模块文件不再重复声明同值）
- **AND** 修改平台 `--ink` 会同时改变该模块页面

#### Scenario: 作用域之外无影响

- **WHEN** 修改 `tokens/ops-console.css` 中任一差异值
- **THEN** 除该模块页面外，全站其它页面的计算样式不变

#### Scenario: 调用点零改动

- **WHEN** 检查本变更的样式 diff
- **THEN** 模块与组件样式中的 `var(--…)` 引用名与变更前一致（仅删改模块令牌文件）

### Requirement: 模块令牌值写真实值

模块令牌的差异值 SHALL 以 `var()` 引用素材库原子，或由原子组合而成；MUST NOT 直接书写颜色 HEX 或裸 px。与平台同值的参数 MUST NOT 出现在模块文件中。

#### Scenario: 模块令牌自持真值

- **WHEN** 检查 `shared/styles/tokens/{module}.css`
- **THEN** 每条声明要么引用素材库原子，要么由原子组合
- **AND** 修改素材库中被该模块引用的原子会改变该模块页面
- **AND** 未被该模块覆盖的名字跟随平台变化

### Requirement: 字面量例外清单受门禁白名单约束

以下位置 SHALL 允许字面量，且 MUST 由门禁白名单显式登记；白名单之外出现字面量即失败：

| 例外 | 范围 | 约束 |
|---|---|---|
| 统计图表 | ECharts 系列色 / canvas 绘制色 | 只允许出现在 3 个图表色表文件（`dashboard/helpers/chartTheme.ts`、`bug-manager/helpers/bugDistribution.ts`、`task-list/helpers/task-stats.ts`）；其余脚本 MUST 以 `var()` 或 `--c-*` 字符串引用；`device-pool/constants.ts` 的图标渐变已在本次令牌化，移出例外清单 |
| 沙箱文档外壳 | `shared/helpers/report-html.ts` 生成文档的内联样式 | 该文档是独立打开的沙箱页，无法引用平台样式表，只允许此文件承载外壳底色 |
| 字体资源 | `public/fonts/fonts.css` 的 `@font-face` | 只登记字体文件与家族名；字号与字体族选择仍走令牌 |
| SVG 图形量 | 无单位 `stroke-width`（如 `2.4` / `8.4`） | 属图形绘制参数，不计入样式字面量基线与调色板 |

#### Scenario: 图表例外不扩散

- **WHEN** 检索 `.vue` / `.css` / `.ts` / `.js` 中的十六进制色值
- **THEN** 命中数全部落在令牌层或上述 3 个图表色表文件内
- **AND** 非图表脚本（含 `device-pool/constants.ts`）命中数为 `0`

#### Scenario: 弹层不受模块覆盖

- **WHEN** 模块页面内打开 `el-dialog` / `el-drawer`
- **THEN** 弹层颜色取 `tokens.css`，MUST NOT 受模块令牌覆盖（弹层 Teleport 到 `body`，模块作用域不可达）

### Requirement: 默认 UI 字体为鸿蒙黑体，手写体退为装饰位

`shared/styles/tokens.css` 的 `--font-body` MUST 以 `HarmonyOS Sans SC` 为首族，回退链 MUST 依序为 `PingFang SC` → `Noto Sans SC` → `Microsoft YaHei` → `system-ui`。

手写体 MUST 只以装饰位存在：`--font-hand` MUST 为 `TaskPilotNaipao`（拉丁与符号，`unicode-range` 限定）→ `TaskPilotChinese`（中文）→ `HarmonyOS Sans SC` → 系统栈，且 MUST 只被 `--font-card-title` 消费。`TaskPilotNaipao` / `TaskPilotChinese` MUST NOT 出现在 `--font-body` 或 `--font-card` 的族列表里。

`--font-card` MUST 是 `var(--font-body)` 的别名；`--font-card-number` MUST 以 `TaskPilotLatin`（Cabin Sketch）打头后回落到 `--font-body`。`--font-brand` MUST 继续以 `Ziku FeiYang` 为首族，缺字时回落到鸿蒙。

`body` MUST 保留 `font-synthesis: weight`：鸿蒙 400 / 600 / 700 由真字重渲染，`--font-weight-heavy`（800）仍由浏览器合成；各边界 MUST NOT 声明 `font-synthesis: none`。

登录页页脚 MUST 显著声明「字体 HarmonyOS Sans SC」，以满足 HarmonyOS Sans 许可条件①（软件内声明使用了该字体）。

#### Scenario: 全站默认文字由鸿蒙渲染

- **WHEN** 打开登录页、`/dashboard`、`/tasks`，读取 `body` 与 `.wb-shell` 的计算 `font-family`
- **THEN** 首族为 `HarmonyOS Sans SC`
- **AND** 回退链依序含 `PingFang SC`、`Noto Sans SC`、`Microsoft YaHei`

#### Scenario: 手写体只出现在卡片标题装饰位

- **WHEN** 读取卡片标题与卡片正文的计算 `font-family`
- **THEN** 卡片标题首族为 `TaskPilotChinese`（中文）/ `TaskPilotNaipao`（拉丁），且其回退链含 `HarmonyOS Sans SC`
- **AND** 卡片正文首族为 `HarmonyOS Sans SC`，且 `--font-body` 的族列表内不含任何 `TaskPilot*`

#### Scenario: 品牌字不受影响

- **WHEN** 检查侧栏品牌、页头标题与登录页 Hero 标题的计算 `font-family`
- **THEN** 首族仍为 `Ziku FeiYang`，缺字时回落到鸿蒙

#### Scenario: 字重按真字重与合成分工渲染

- **WHEN** 在 `/tasks`、`/dashboard`、卡片与侧栏上读取 400 / 600 / 700 / 800 文本节点的计算 `font-synthesis`
- **THEN** 计算值均为 `weight`，不存在被局部改成 `none` 的作用域
- **AND** 700 文本由 `HarmonyOS Sans SC` 的 Bold 档渲染，不依赖合成加粗

#### Scenario: 许可声明随主字体同步

- **WHEN** 打开登录页读取页脚文案
- **THEN** 文案中出现「HarmonyOS Sans SC」
- **AND** 不再声明使用了手写体作为全站字体

#### Scenario: 平台前端与执行报告重新同族

- **WHEN** 对比平台 `--font-body` 与 AI 执行报告 HTML 的正文 `--app-font`
- **THEN** 两者首族均为 `HarmonyOS Sans SC`
- **AND** 报告侧的字体内联与回退策略不变（断网时回落系统字体栈且不报错）

### Requirement: 字体二进制以 woff2 入库

`frontend/public/fonts/harmonyos-sans/` MUST 入库三个 woff2（Regular / Semibold / Bold），由华为官方原包 TTF 无损转码而来；对应 `@font-face` 的 `src` MUST 指向 woff2 并保留 `font-display: swap`。

官方原包 TTF MUST NOT 入库，`.gitignore` MUST 继续忽略 `frontend/public/fonts/harmonyos-sans/*.ttf`。

`python -m utils.fetch_fonts` MUST 保留为升级与重建工具：幂等地取用官方 TTF 并生成同名 woff2；取用失败 MUST 只打印可操作提示并以 0 退出，MUST NOT 删除已入库的 woff2。

`npm run dev` 与 `npm run build` MUST NOT 依赖外网：构建入口 MUST NOT 在缺字体时自动下载；三档 woff2 有缺失时 MUST 构建失败并打印重建指令，MUST NOT 静默退化到系统字体。

转码 MUST 是无损容器转换：解压后的字形与字体表 MUST 与官方包一致（不裁字形、不切片、不改表）。许可文件 `LICENSE_Fonts` 与 `README.md` MUST 随目录入库，`README.md` 的合规表 MUST 把第②条记为「容器格式转换（TTF→woff2），字形与表数据未改动」。

#### Scenario: 字体二进制以 woff2 入库

- **WHEN** 在全新克隆的仓库里执行 `git ls-files frontend/public/fonts/harmonyos-sans`
- **THEN** 列出三个 `.woff2` 与 `harmonyos-sans.css` / `README.md` / `LICENSE_Fonts`
- **AND** 不出现任何 `.ttf` 文件

#### Scenario: 字体声明指向 woff2

- **WHEN** 检查 `harmonyos-sans.css` 的三条 `@font-face`
- **THEN** `src` 均形如 `url("./HarmonyOS_SansSC_<Weight>.woff2") format("woff2")`
- **AND** 每条都带 `font-display: swap`

#### Scenario: 构建不依赖外网且缺字体即失败

- **WHEN** 断网执行 `npm run build`
- **THEN** 构建成功，不发起任何字体下载
- **AND** 当三个 woff2 中任意一个被删除后再次构建时，构建以非零退出码失败并打印 `python -m utils.fetch_fonts` 重建指令

#### Scenario: 转码无损可校验

- **WHEN** 用 `fontTools` 解出 woff2 的字体表并与同版本官方 TTF 比对 `glyf` / `loca` / `name` / `OS/2`
- **THEN** 表内容一致，字形数量与族名不变

#### Scenario: 取用工具幂等且不破坏已入库资产

- **WHEN** 在 woff2 已就位时执行 `python -m utils.fetch_fonts`
- **THEN** 跳过下载直出结果并以 0 退出
- **AND** 外部取用失败时只打印提示，已入库的 woff2 仍完整可读

### Requirement: 软口径视觉值受只降不增基线约束

样式中的间距、尺寸、行高、字距、描边宽度与 z-index 的可视值 MUST 优先取自令牌。令牌层之外现存且暂未收口的字面量 SHALL 按文件、按类别登记为基线（`frontend/tests/style-literal-baseline.json`），门禁 MUST 在任一文件任一类别的实际命中数超过基线时以非 0 退出；实际命中数低于基线时门禁 MUST 通过并提示可下调基线。基线文件缺失时系统 MUST 以空基线（全 0）判定并失败，MUST NOT 静默放行。下调 MUST 在同一变更内同步更新基线。

#### Scenario: 新增字面量被阻断

- **WHEN** 某文件新增一处 `padding: 6px` / `width: 26px` / `line-height: 1.55` / `z-index: 20` 等未取令牌的字面量，使该类别命中数超过基线
- **THEN** `npm run lint:styles` MUST 以非 0 退出并报出文件、行号与类别
- **AND** 修复方式为改用令牌或在该变更内登记新的基线值（后者 MUST NOT 被用于新增功能）

#### Scenario: 收口后基线下调

- **WHEN** 某文件把字面量换成令牌，使命中数低于基线
- **THEN** 门禁通过，并提示该文件基线可下调
- **AND** 同一变更 MUST 更新 `style-literal-baseline.json`

#### Scenario: 基线缺失不静默放行

- **WHEN** `style-literal-baseline.json` 不存在或不可解析
- **THEN** 门禁 MUST 以空基线判定并失败，提示先运行基线生成命令

### Requirement: 非令牌层自定义属性不得持有真值

令牌层之外的样式载体（`shared/styles/cards.css`、`shared/styles/sketched-kit.css`、`shared/styles/motion.css`、组件 `<style>` 等）中声明的自定义属性，其值 MUST 由 `var()` / `calc()` / `color-mix()` 派生，或为结构性零值；MUST NOT 直接携带颜色或 px 真值。派生值依赖的变量 MUST 在 `:root`、该边界或消费元素上可解析。

#### Scenario: 裸色变量被阻断

- **WHEN** 某非令牌层样式表声明 `--el-button-bg-color: #f0c090`
- **THEN** `npm run lint:styles` MUST 以非 0 退出
- **AND** 修复方式为删除死代码，或把色值登记进令牌层后以 `var()` 引用

#### Scenario: 派生表达式通过

- **WHEN** 某自定义属性的值为 `var(--size-stroke-sketch) solid color-mix(in srgb, var(--card-accent) 42%, var(--app-bg-card))`
- **THEN** 门禁通过（无颜色或 px 真值，几何量来自令牌）

#### Scenario: 结构性零值通过

- **WHEN** 自定义属性只为复位而声明（`0` / `0deg` / `0px` / `auto`）
- **THEN** 门禁通过，不计入字面量基线

### Requirement: 脚本侧颜色只允许出现在图表色表白名单

`.ts` / `.js` 与 `.vue` 的 `<script>` 中的颜色字面量 MUST 只出现在登记白名单的图表色表文件内；其它脚本 MUST 以 `var(--…)` 字符串、`--c-*` 引用或令牌常量表达颜色。白名单外的颜色字面量 MUST 使门禁失败。

#### Scenario: 非白名单脚本带色值被阻断

- **WHEN** 某模块 `constants.ts` 直接写 `linear-gradient(135deg,#95D5B2,#52b788)`
- **THEN** `npm run lint:styles` MUST 以非 0 退出
- **AND** 修复方式为把色值登记到该模块令牌文件并以 `var()` 引用

#### Scenario: 白名单图表色表通过

- **WHEN** `chartTheme.ts` / `bugDistribution.ts` / `task-stats.ts` 内出现十六进制系列色
- **THEN** 门禁通过，且这些文件 MUST NOT 新增到 `.vue` / `.css` 样式块中
- **AND** 沙箱文档外壳 `shared/helpers/report-html.ts` 的内联底色同样在白名单内

#### Scenario: 页面图标渐变走令牌

- **WHEN** 检查各模块页头的 `iconGradient`
- **THEN** 其值 MUST 由 `var(--c-*)` 或模块令牌组成，MUST NOT 含十六进制字面量

#### Scenario: 页面脚本里的图表色同样收口

- **WHEN** 某 `.vue` 组件的 `<script>` 内写 ECharts 轴色或系列色
- **THEN** 该色值 MUST 来自本模块图表色表常量，命中裸字面量即门禁失败
- **AND** 图表色表文件仍只允许 3 个 `.ts` + 沙箱文档外壳
