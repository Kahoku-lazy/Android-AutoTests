# frontend-visual-materials Specification

## Purpose

定义 `visual-materials.css` 这一层纯数据素材库：只放具体样式数据（颜色、长度、字号、字重、行高、字距、时长、缓动、层级、字体族），不含任何用途、组件或模块语义；其它令牌文件只决定「怎么用」。

## Requirements

### Requirement: 素材库是唯一原始数据源

`frontend/src/shared/styles/visual-materials.css` SHALL 是前端样式中唯一允许出现**原始颜色与原始长度字面量**的文件。其余令牌文件（`tokens.css`、`tokens/*.css`）与所有消费样式（`modules/**`、`shared/components/**`、`views/**`、`style.css`）MUST 只通过 `var()` / `calc()` / `color-mix()` 组合素材库原子，MUST NOT 写裸色值或裸 px；结构性零值（`0` / `0px` / `0deg`）与 `color-mix()` 的百分比除外。

#### Scenario: 素材库之外没有裸色与裸 px

- **WHEN** 扫描 `visual-materials.css` 之外的令牌文件与样式文件
- **THEN** 裸色值命中数为 0，裸 px 命中数不超过已登记基线
- **AND** 每个外观值都能回溯到素材库的某个原子

#### Scenario: 模块令牌只做用途映射

- **WHEN** 检查 `tokens/{module}.css` 与 `tokens/sidebar.css`
- **THEN** 每条声明要么引用素材库原子，要么由原子组合而成
- **AND** 文件中不出现十六进制色值与裸 px

### Requirement: 素材库不含业务语义

素材库内的声明名 SHALL 只描述数据本身；MUST NOT 出现 `--app-*`、`--comp-*`、`--c-*`、`--ink`、`--paper`、`--el-*`、模块前缀或任何用途词（如 primary、danger、sidebar、dialog）。用途 SHALL 由 `tokens.css` 与模块令牌以别名表达。

#### Scenario: 素材库只放数据名

- **WHEN** 检索素材库的声明名
- **THEN** 命中 `--app-` / `--comp-` / `--c-` / `--el-` / 模块前缀的次数为 0
- **AND** 同一用途的多种用法只在语义层出现，不在素材库复制数据

### Requirement: 颜色原子按六段公式命名

颜色原子 SHALL 命名为 `--color-<色相>-<L 两位>-s<S 两位>[-a<alpha 两位>]-<功能>-ui`。色相 MUST 取自封闭词表（white / ink / red / orange / yellow / lime / green / teal / cyan / blue / indigo / violet / purple）；L 与 S MUST 由色值实测（HSL）；alpha 段 MUST 位于彩度之后、功能之前；功能 MUST 取自封闭词表；场景在本文件固定为 `ui`。MUST NOT 使用序号兜底名，MUST NOT 把用途写进色相段。

#### Scenario: 新颜色按公式登记

- **WHEN** 新增一个色值
- **THEN** 其名形如 `--color-teal-30-s59-fill-ui`
- **AND** L/S 与实测一致，alpha 只在半透明时出现

#### Scenario: 旧编号错误以实测为准

- **WHEN** 旧名与实测 L/S 不符（如旧 `lime-94` 实测 L92、旧 `orange-76` 实测 L81）
- **THEN** 新名 MUST 以实测值重写，MUST NOT 抄旧编号

### Requirement: 标量按值命名

长度、行高、时长、层级与字重 SHALL 按数值命名：长度为 `--px-<值>`，视口类长度可保留单位为 `--rem-<值>`；小数用连字符（如 `--px-1-5`），角度为 `--deg-<值>`（负值用 `neg` 前缀，如 `--deg-neg-08`），百分比为 `--pct-<值>`，行高为 `--lh-<值>`，时长为 `--ms-<毫秒>`，层级为 `--z-<数值>`，字重为 `--font-weight-<400…800>`。字距因带符号与 `em` 单位 MAY 保留 `--tracking-<档位>`；缓动 MAY 保留 `--ease-<名称>`。

#### Scenario: 长度名即数值

- **WHEN** 读取任一长度原子
- **THEN** 其名与值一致（`--px-16` → `16px`）
- **AND** 需要新长度时先复用同值原子，MUST NOT 为同一数值造第二个名字

#### Scenario: 组合值留在语义层

- **WHEN** 需要不对称圆角、阴影或渐变
- **THEN** 该组合值 MUST 在 `tokens.css` 由素材库原子拼出，MUST NOT 以新原子登记

### Requirement: 旧颜色名一次性迁移

旧颜色原子名 SHALL 在本次变更内被全部替换：`tokens.css` 删除旧名，`frontend/src/**` 中全部 `var(--color-*)` 引用改为新名，MUST NOT 保留兼容别名。迁移 MUST 等值：每个旧名的解析值与新名逐一相同。

#### Scenario: 无旧名残留

- **WHEN** 检索旧颜色原子名
- **THEN** 声明与引用命中数均为 0
- **AND** 87 个旧名与新名按色值一一对应，0 处缺失、0 处一对多

#### Scenario: 迁移不改变渲染

- **WHEN** 对比迁移前后代表页的计算样式
- **THEN** 全元素样式指纹差异为 0，控制台 0 报错
