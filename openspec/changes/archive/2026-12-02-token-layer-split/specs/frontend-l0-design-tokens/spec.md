## ADDED Requirements

### Requirement: 令牌真值只存在于 shared/styles 的令牌层

前端样式中所有**颜色、字体、几何、阴影、动效、层级**的字面量 SHALL 只出现在 `frontend/src/shared/styles/tokens.css` 或 `frontend/src/shared/styles/tokens/*.css`。其余任何样式载体（`modules/**`、`shared/components/**`、`views/**`、`style.css`、组件 `<style>`）MUST 通过 `var()` 引用，MUST NOT 出现上述类别的字面量。

令牌层 SHALL 按参数大类完整覆盖：**颜色 / 字体 / 几何 / 阴影 / 动效 / 层级**；缺失某一类时该模块 MUST 在自己的令牌文件中补齐，不得回落到平台文件。

#### Scenario: 消费点不写字面量

- **WHEN** 静态校验扫描 `modules/**`、`shared/components/**`、`views/**` 的样式块
- **THEN** 颜色、尺寸、圆角、阴影、时长、层级字面量命中数为 `0`
- **AND** 所有外观属性值形如 `var(--…)`

#### Scenario: 令牌层外无真值

- **WHEN** 检索全部 `.vue` / `.css` 文件中的 `#` 色值与尺寸字面量（令牌层除外）
- **THEN** 仅剩已登记例外

#### Scenario: 参数大类不缺项

- **WHEN** 打开任一 `tokens/{module}.css`
- **THEN** 该模块实际使用的六类参数（颜色/字体/几何/阴影/动效/层级）中，凡有使用的类别 MUST 在该文件内声明真值

### Requirement: 模块令牌以同名真值覆盖自身作用域

`shared/styles/tokens/{module}.css` SHALL 以该模块的**页面根类**为唯一作用域，用**与平台同名**的自定义属性声明该模块的参数真值；MUST NOT 发明新的命名空间前缀，MUST NOT 声明在 `:root`。

消费侧样式 MUST 继续使用平台名（如 `var(--ink)`、`var(--app-space-md)`），SHALL NOT 因本变更改写调用点。

#### Scenario: 同名覆盖生效

- **WHEN** 在 `.bug-workbench` 作用域内渲染共享组件 `DoodleBtn`
- **THEN** 该组件解析到的 `--ink` / `--btn-accent` 等值来自 `tokens/bug-manager.css`
- **AND** 同一组件在其它模块页根或 `:root` 下解析到 `tokens.css` 的值

#### Scenario: 作用域之外无影响

- **WHEN** 修改 `tokens/bug-manager.css` 中任一值
- **THEN** 除该模块页面外，全站其它页面的计算样式不变

#### Scenario: 调用点零改动

- **WHEN** 检查本变更的样式 diff
- **THEN** 模块与组件样式中的 `var(--…)` 引用名与变更前一致（仅新增令牌文件与删除旧模块令牌文件）

### Requirement: 模块令牌值写真实值

模块令牌的值 SHALL 直接书写字面量真值（颜色 HEX / 尺寸 px / 阴影 / 时长），MUST NOT 以 `var()` 引用平台原子。

#### Scenario: 模块令牌自持真值

- **WHEN** 检查 `shared/styles/tokens/{module}.css`
- **THEN** 每条声明都是字面量真值，且被对应模块的样式消费
- **AND** 修改平台 `tokens.css` 的任一原子不会改变该模块页面的计算样式

### Requirement: 字面量例外清单受门禁白名单约束

以下位置 SHALL 允许字面量，且 MUST 由门禁白名单显式登记；白名单之外出现字面量即失败：

| 例外 | 范围 | 约束 |
|---|---|---|
| 统计图表 | ECharts 系列色 / canvas 绘制色 | 现分布在 5 个 helpers/constants 文件（`chartTheme.ts`、`bugDistribution.ts`、`task-stats.ts`、`DashboardView.logic.ts`、`device-pool/constants.ts`）；合并为单处列为后续项，本变更只保证不扩散到 `.vue` / `.css` |
| 字体资源 | `public/fonts/fonts.css` 的 `@font-face` | 只登记字体文件与家族名；字号与字体族选择仍走令牌 |

#### Scenario: 图表例外不扩散

- **WHEN** 检索 `.vue` / `.css` 中的十六进制色值
- **THEN** 命中数全部落在令牌层或图表常量文件内

#### Scenario: 弹层不受模块覆盖

- **WHEN** 模块页面内打开 `el-dialog` / `el-drawer`
- **THEN** 弹层颜色取 `tokens.css`，MUST NOT 受模块令牌覆盖（弹层 Teleport 到 `body`，模块作用域不可达）

## MODIFIED Requirements

### Requirement: 主 token 是颜色与规格的唯一登记处

共享层主 token SHALL 以按颜色命名的原子登记全部字面量色值；**模块令牌文件 `shared/styles/tokens/{module}.css` 与 `tokens/sidebar.css` 同样 SHALL 直接持有字面量真值**，是模块与侧栏参数的唯一声明位置。其他任何位置（组件层、Element Plus 覆盖、页面样式）MUST 通过 `var()` 引用。

#### Scenario: 新增色值先登记原子

- **WHEN** 任一模块或组件需要一个主 token 中尚不存在的色值
- **THEN** 该色值 MUST 先作为颜色原子登记于主 token，消费处 MUST 以 `var()` 引用该原子

#### Scenario: 同值不重复声明

- **WHEN** 对主 token 运行静态校验
- **THEN** 同一色值的字面量在 `tokens.css` 中 MUST 只出现一次
- **AND** 模块令牌文件中允许出现与主 token 相同的取值（自持所需），但 MUST NOT 与主 token 原子值冲突

#### Scenario: 门禁拦截白名单外的字面量

- **WHEN** 任一不在令牌路径白名单内的声明写入颜色或尺寸字面量
- **THEN** 样式门禁 MUST 以非 0 退出，并指出该声明与所在文件行号

### Requirement: 模块令牌按模块落文件

每个拥有模块级参数的模块 SHALL 在 `shared/styles/tokens/` 下提供 `{module}.css`，其内容 SHALL 覆盖该模块实际使用的全部参数类别；`modules/**` 目录内 MUST NOT 存在任何含有真值的令牌声明；只允许值全部为 `var()` 的局部传参槽（如 `--sp-color`）。

#### Scenario: 模块级令牌的落点

- **WHEN** 某模块需要自己的颜色或尺寸
- **THEN** 该声明 MUST 位于 `shared/styles/tokens/{module}.css`，作用域为该模块页根类
- **AND** MUST NOT 出现在 `modules/{module}/` 下的任何文件

#### Scenario: 模块目录零真值

- **WHEN** 静态校验扫描 `modules/**`
- **THEN** 值中含颜色/尺寸字面量的自定义属性声明命中数为 `0`
- **AND** 仅允许值为 `var()` 的局部传参槽存在

#### Scenario: 迁移后共享层无模块令牌

- **WHEN** 静态校验扫描 `shared/styles/tokens.css` 与 `shared/styles/tokens/**`
- **THEN** 其中 MUST NOT 存在 `--ai-*` / `--case-*` 等**模块前缀家族**声明（本变更取消模块命名空间，改用同名覆盖）
- **AND** 模块文件内的声明名 MUST 全部是平台已有的同名自定义属性

## REMOVED Requirements

### Requirement: 模块令牌值引用主 token

**Reason**: 本变更让模块令牌自持真值（写 `#1e1e24` 而非 `var(--color-indigo-13)`），与「值必须引用主 token 原子」直接冲突，整条移除并由新增的「模块令牌值写真实值」取代。
