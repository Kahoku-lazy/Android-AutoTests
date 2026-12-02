## Why

前端样式的"真值"现在散在四处：`tokens.css`（381 条）、`modules/*/tokens.css`（11 条）、`AppSidebar.style.css`（39 条 `--sidebar-*`）、以及 9 处消费点裸色。结果是：改一个模块的颜色要跨文件找、删一个模块要清引用、也没有任何门禁能拦住"随手写个色值"。需求方要求：真值只住在 `shared/styles` 的令牌层，模块各自自持，其余位置一律只写 `var()`。

## What Changes

- **新建模块令牌文件** `shared/styles/tokens/{module}.css` × 10：以模块页根类为作用域，用**同名 + 真值**覆盖该模块用到的全部参数（颜色 / 字体 / 几何 / 阴影 / 动效 / 层级）。
- **新建** `shared/styles/tokens/sidebar.css`：收编 `AppSidebar.style.css` 里的 39 条 `--sidebar-*`。
- **`tokens.css` 收敛**：只留平台层真值，收编现有 9 处消费点裸色与 6 处非令牌 hex。
- **删除** `modules/ai-assistant/tokens.css`、`modules/case-manager/tokens.css`（11 条迁入对应模块文件）。
- **门禁三条**：路径白名单（只有 `shared/styles/tokens.css` 与 `tokens/**` 可写字面量）、值白名单、模块文件必须作用域化。
- **例外**：ECharts / canvas 绘制色；`public/fonts/fonts.css` 的 `@font-face` 资源登记。
- **BREAKING**（对样式作者）：模块目录内不得再声明任何令牌；模块样式不得直写颜色/尺寸字面量；`--el-*` 不得被模块覆盖。
- **调用点 0 处改动**：样式里继续写 `var(--ink)` / `var(--app-space-md)`，模块作用域内自动命中模块真值。

## 关联文档

无关联 PRD：本单是设计令牌层与样式门禁的重构，不改变页面可见行为（验收为像素零差异）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `frontend-l0-design-tokens`: 令牌真值的唯一存放层、模块令牌的新落点与写法（同名 + 真值 + 全量）、参数类别覆盖、字面量例外清单、门禁三条。

## Impact

- 令牌层：`frontend/src/shared/styles/tokens.css`、新增 `tokens/sidebar.css` 与 10 个 `tokens/{module}.css`。
- 组件与模块：`shared/components/AppSidebar.style.css`（39 条迁出）、`shared/components/{DoodleBtn,KpiCard,SketchCard}.vue`（9 处裸色）、10 个模块目录（令牌迁出、样式只留 `var()`）。
- 门禁：`frontend/tests/check-style-gates.mjs`（G2 改为路径白名单 + 新增值白名单与作用域校验）。
- 不在本单：图表主题重构、多主题（深色）方案、组件局部 271 条别名的最终归类。
