## MODIFIED Requirements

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

### Requirement: 颜色原子以调色板为准且只降不增

素材库的颜色原子 SHALL 收敛为一套经感知聚类确定的调色板：每个原子 MUST 属于该调色板，原子总数 MUST NOT 超过登记上限，命名 MUST 命中六段公式，SHALL NOT 再出现序号兜底名。调色板之外的色值 MUST NOT 进入素材库。

#### Scenario: 新颜色需求先复用调色板

- **WHEN** 开发需要一个新的颜色或透明度
- **THEN** MUST 先复用调色板内最接近的原子；确需新增 MUST 先修订调色板并同步上限

#### Scenario: 门禁拦截调色板外原子

- **WHEN** 静态校验扫描素材库
- **THEN** 颜色原子总数 MUST ≤ 登记上限、每个原子名 MUST 命中六段公式
- **AND** 任一不合规命中即 exit 非 0

### Requirement: 模块令牌值写真实值

模块令牌的差异值 SHALL 以 `var()` 引用素材库原子，或由原子组合而成；MUST NOT 直接书写颜色 HEX 或裸 px。与平台同值的参数 MUST NOT 出现在模块文件中。

#### Scenario: 模块令牌自持真值

- **WHEN** 检查 `shared/styles/tokens/{module}.css`
- **THEN** 每条声明要么引用素材库原子，要么由原子组合
- **AND** 修改素材库中被该模块引用的原子会改变该模块页面
- **AND** 未被该模块覆盖的名字跟随平台变化

### Requirement: Element Plus 覆盖引用主 token 原子

主题对 Element Plus 变量的覆盖 MUST 引用素材库原子或其语义别名，SHALL NOT 直接书写字面量色值。

#### Scenario: EP 覆盖不再直写字面量

- **WHEN** 静态校验扫描主题文件的 `--el-*` 声明
- **THEN** 其值 MUST 全部为 `var()` 引用，字面量命中 MUST 为 0
