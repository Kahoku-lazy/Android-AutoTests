# 主题样式修改 · 令牌先行顺序

> 归属：`frontend/src/shared/styles/` 与各消费点 ｜ 类型：前端主题样式流程
> 代码真相源：`frontend/src/shared/styles/tokens.css`、`frontend/src/shared/styles/tokens/*.css`
> 机器校验：`cd frontend && npm run lint:styles && npm run typecheck && npm run lint:lines`
> 上级约束：根 `AGENTS.md`、`frontend/AGENTS.md`、doodle-craft
> 适用：页面背景、卡片/表格/阴影/混色表面、登录页、app-shell 装饰层的换色与换肤

## 1. 一句话

**先定令牌归属、先写令牌，再改组件与主题表面；组件 CSS 只写 `var()`。**
顺序反了就会返工：要么颜色散落在 SVG 属性和组件里，要么改一个令牌把所有卡片、表格、阴影、登录页一起染色。

## 2. 先定归属，再动代码

主题值按角色分开，归属不能混：

| 角色 | 令牌 | 记录位置 | 消费方 |
|---|---|---|---|
| 非登录页页面背景 | `--paper`（可为渐变） | `shared/styles/tokens.css`（T0） | `body`、`.app-shell` |
| 页面颜色槽 | `--paper-base` | T0 | `--el-bg-color-page` 等只接受颜色的位置 |
| 登录页背景 | `--login-bg` | T0 | `LoginView.style.css` |
| 卡片/按钮/弹窗 | `--app-bg-card` | T0；模块有差异才在 `tokens/<module>.css` 同名覆盖 | 卡片、按钮、抽屉、弹窗 |
| 表格/表纸 | `--app-table-bg` | T0；模块差异同上 | 表格 hover、ops 表/抽屉/身份列 |
| 阴影混色基数 | `--app-shadow-base` | T0；模块差异同上 | cards.css、KpiCard、part-card、BUG/报告 |
| 渐变/标签混色基数 | `--app-tint-base` | T0；模块差异同上 | AI 标记、evals、chat、part-card |
| app-shell 表面/纹路 | `--dash-bg-*` | `tokens/backdrop.css`（selector `.app-shell--backdrop`） | `App.vue`、页头、章节板、页脚、侧栏 |
| 纸面纹路语义色 | `--comp-paper-mark-*` | T0 定义默认；`.app-shell--backdrop` 内覆盖 | `PaperDoodles` |

**模块令牌文件的职责**：只记录该模块确实不同的表面值，用「同名 + 真值」覆盖；不得再定义 `--paper`，页面背景只能有一个来源。

## 3. 正确顺序

### 3.1 事实核查

- 先找出页面背景的真实来源：`body`、`.app-shell`、页头、章节板、侧栏分别用了什么。
- 用 `rg "var\(--paper\)"` 统计所有消费点，按「页面 / 卡片 / 表格 / 阴影 / 混色 / 登录 / 装饰」分类。
- 不要假设 `--paper` 只代表页面背景；先确认它是否同时被卡片、表格、阴影、`color-mix`、登录页复用。

### 3.2 定作用域与令牌名

- 页面级：T0 `tokens.css`。
- 模块级：`tokens/<module>.css`，selector 必须是模块根类（如 `.dashboard-workbench`）。
- app-shell 装饰层：`tokens/backdrop.css`，selector `.app-shell--backdrop`；若新建令牌文件，必须同步 `frontend/tests/check-style-gates.mjs` 的 `MODULE_ROOTS`。
- 一个令牌只回答一个问题：`--paper` 只做页面背景，`--app-bg-card` 只做卡片，`--app-shadow-base` 只做阴影基数，`--login-bg` 只做登录页。

### 3.3 先写令牌

- 颜色优先用现有调色板原子 + `color-mix`，不新造十六进制。
- 确需新色值时，写在对应令牌文件，并登记 `frontend/tests/token-values.json`。
- 页面背景如果是渐变，令牌值是 `radial-gradient(...)` / `linear-gradient(...)`，**只能用于 `background`**；同时保留一个 `--paper-base` 颜色令牌给 `background-color` / Element Plus 的页面色槽。
- 不要把渐变令牌放进 `color-mix()`，也不要用 `background-color: var(--paper)` 消费渐变。
- 模块令牌文件不得出现 `--paper` 覆盖。

### 3.4 再改消费点

- 组件 CSS、模块 CSS 一律 `var()`；页面背景用 `background: var(--paper)`，不要用 `background-color`。
- SVG 装饰：颜色必须走 CSS 类 + `var()`；**禁止**在 `<stop stop-color="#...">`、`fill="#..."` 里写十六进制。
- `--el-bg-color` 指 `--app-bg-card`，`--el-bg-color-page` 指 `--paper-base`，不要都指 `--paper`。
- 登录页单独消费 `--login-bg`，不复用 `--paper`。

### 3.5 再改主题表面

- 页头、章节板、侧栏、页脚的透明/半透明规则只引用 `--dash-bg-*`。
- 主题表面规则写在 `App.vue` 的 `.app-shell--backdrop` 作用域或模块样式里，不要在模板里写内联颜色。
- 如果主题最终由 `--paper` 承载，删除重复的装饰层组件（例如旧的 `AppBackdrop.vue`），避免「令牌 + 叠层」两套主题同时存在。

### 3.6 门禁、测试、截图

```powershell
cd frontend
npm run lint:styles
npm run typecheck
npm run lint:lines
npx vitest run tests/dashboard tests/ai-assistant
```

- 门禁通过不等于令牌合规：`lint:styles` 只扫 `<style>` 块和 `.css`，**不扫 `.vue` 模板里的 SVG 属性**。
- 检查 `存量清单：场景名/模块名别名` 条数不能增加；新增令牌尽量避开 `--app-bg-*` 这类存量前缀（例如用 `--app-table-bg` 而不是 `--app-bg-table`）。
- 至少截图：仪表盘、任务、设备、用例、BUG、报告、用户管理，以及登录页。

## 4. 本次实际踩过的反例

| 反例 | 后果 | 正确做法 |
|---|---|---|
| 第一版把 8 个渐变色写死在 `AppBackdrop.vue` 的 `<stop stop-color="#...">` | `lint:styles` 绿，但颜色完全不在令牌层；换主题要改组件 | 先写 `tokens/backdrop.css`，SVG 用 class + `var()` |
| 写完样式才补 1 条 `--dash-bg-board` | 返工搬令牌；页面/表面归属仍然混乱 | 先定归属，再写令牌，最后改样式 |
| `--dash-bg-strength` 声明在 `App.vue`（root 边界），引用在 `shared` 组件 | `lint:styles` G6 跨边界失败 | 令牌声明在消费方同边界，或放 T0 |
| `--paper` 同时是页面背景、卡片/表格底、阴影 `color-mix` 基数、登录页背景 | 改 `--paper` 会把所有表面一起染色 | 先拆 `--app-bg-card` / `--app-table-bg` / `--app-shadow-base` / `--app-tint-base` / `--login-bg` |
| 7 个模块令牌文件各自覆盖 `--paper: #f3efe2` | 页面背景有 8 个来源，改主题改不全 | 删除模块 `--paper` 覆盖，页面背景只留 T0 |
| `--paper` 改成渐变后，仍有 `background-color: var(--paper)` 和 `color-mix(..., var(--paper))` | 渐变进颜色槽，样式静默失效 | 页面用 `background`；颜色槽用 `--paper-base`；`color-mix` 用表面令牌 |

## 5. 交付前检查清单

- [ ] 令牌归属表先写清楚：页面 / 卡片 / 表格 / 阴影 / 混色 / 登录 / 装饰。
- [ ] 新令牌先落在 T0 或对应模块/作用域令牌文件，值来自现有调色板或已登记色值。
- [ ] 模块令牌文件没有 `--paper` 覆盖。
- [ ] 组件与模板里的 SVG 属性没有颜色字面量。
- [ ] `--paper` 只用于 `background`；颜色槽使用 `--paper-base`。
- [ ] 没有 `color-mix(..., var(--paper))`、`background-color: var(--paper)`。
- [ ] `--el-bg-color` / `--el-bg-color-page` 已分别指到卡片与页面颜色槽。
- [ ] 登录页使用独立 `--login-bg`。
- [ ] 删除重复的装饰层组件与临时令牌。
- [ ] `lint:styles`、`typecheck`、`lint:lines`、模块测试、七路由 + 登录页截图全部完成。

## 6. 相关文件

- T0 与调色板：`frontend/src/shared/styles/tokens.css`
- 模块令牌：`frontend/src/shared/styles/tokens/<module>.css`
- app-shell 作用域：`frontend/src/shared/styles/tokens/backdrop.css`
- 门禁：`frontend/tests/check-style-gates.mjs`、`frontend/tests/token-values.json`
- 全局页面组件：`frontend/src/App.vue`、`frontend/src/style.css`
- 登录页：`frontend/src/views/LoginView.style.css`
