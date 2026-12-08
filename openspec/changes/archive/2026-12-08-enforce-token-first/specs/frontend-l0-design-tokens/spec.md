## MODIFIED Requirements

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

### Requirement: 令牌真值只存在于 shared/styles 的令牌层

前端样式中所有**颜色、字体、几何、阴影、动效、层级**的字面量 SHALL 只出现在 `frontend/src/shared/styles/tokens.css` 或 `frontend/src/shared/styles/tokens/*.css`。其余任何样式载体（`modules/**`、`shared/components/**`、`views/**`、`style.css`、组件 `<style>`）MUST 通过 `var()` 引用，MUST NOT 出现上述类别的字面量。

令牌层 SHALL 按参数大类完整覆盖：**颜色 / 字体 / 几何 / 阴影 / 动效 / 层级**，覆盖责任在平台 `tokens.css`；模块只在取值与平台不同时于自己的令牌文件补差异，MUST NOT 用与平台同值的重复声明充数。

#### Scenario: 消费点不写字面量

- **WHEN** 静态校验扫描 `modules/**`、`shared/components/**`、`views/**` 的样式块
- **THEN** 颜色、间距、尺寸、行高、字距、描边宽度、圆角、阴影、时长、层级字面量命中数不超过已登记基线（见「软口径视觉值受只降不增基线约束」）
- **AND** 所有外观属性值形如 `var(--…)`

#### Scenario: 令牌层外无真值

- **WHEN** 检索全部 `.vue` / `.css` 文件中的 `#` 色值与尺寸字面量（令牌层除外）
- **THEN** 仅剩已登记例外与基线名单

#### Scenario: 参数大类不缺项

- **WHEN** 打开任一 `tokens/{module}.css`
- **THEN** 文件内只出现与平台取值不同的声明与该模块自有令牌
- **AND** 平台已覆盖的类别 MUST NOT 在该文件中再次声明同值，缺项由平台令牌补齐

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

模块令牌的差异值 SHALL 直接书写字面量真值（颜色 HEX / 尺寸 px / 阴影 / 时长），MUST NOT 以 `var()` 引用平台原子去转写同值；与平台同值的参数 MUST NOT 出现在模块文件中。

#### Scenario: 模块令牌自持真值

- **WHEN** 检查 `shared/styles/tokens/{module}.css`
- **THEN** 每条声明都是字面量真值或基于平台原子的派生式，且解析结果与平台同名令牌不同
- **AND** 修改平台 `tokens.css` 中被该模块覆盖的名字不会改变该模块页面
- **AND** 未被该模块覆盖的名字跟随平台变化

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

## ADDED Requirements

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
