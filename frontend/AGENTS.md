# frontend 索引

> 层级：根 `AGENTS.md` → **本文件** → `.agents/rules/frontend/**`
> 页面、接口和样式以代码为准。这里只留规范和入口。

## 技术规范

1. TypeScript 5.4.5，Vue 3.5.46，Vite 6.4.6，Element Plus 2.14.8
2. 其它：Vue Router、ECharts、axios

## 规则

1. 字体遵循 [`font-assets.md`](../.agents/rules/frontend/theme-assets/font-assets.md)。
2. 改模块前读 [`module-rules/`](../.agents/rules/frontend/module-rules/) 下的同名文件。跨模块改动读两份。没有同名文件，就是没有额外的跨模块边界。页面结构、接口字段和样式看代码。
3. 模块不得覆盖侧栏，见 [`sidebar.md`](../.agents/rules/frontend/module-rules/sidebar.md)。
4. 先出方案、不改代码时，走 [`frontend-change-plan.md`](../.agents/docs/workflow/frontend-change-plan.md)。
5. **令牌先行（软约束）**：页面与组件的视觉值优先用令牌，不新增视觉字面量。
   - 颜色、字号、字重、行高、间距、圆角、描边宽度、阴影、动效、尺寸，先找 `src/shared/styles/visual-materials.css`（原始数据）、`src/shared/styles/tokens.css`（语义/组件）与 `src/shared/styles/tokens/{module}.css`（模块差异）的现有令牌。
   - 原始数据只能加到 `visual-materials.css`：颜色按 `--color-<色相>-<L>-s<S>[-a<alpha>]-<功能>-ui` 登记，长度/角度/百分比/行高/时长/层级/字重按值命名（`--px-16` / `--rem-86` / `--deg-135` / `--pct-38` / `--lh-1-25` / `--ms-150` / `--z-60`）；不要在 `tokens.css`、模块令牌或 `modules/**` 里写裸值。模块令牌只声明与平台取值不同的参数，同值继承 `tokens.css`，不重复声明。
   - 允许保留的结构值：`0`、`auto`、`100%`、`1fr`、`flex` 因子、纯布局的 `min()/max()/calc()`；`color-mix()` 的百分比可保留，但基色必须来自令牌。
   - 存量未收口的模块不追溯阻断；新增或修改的页面、组件、样式必须按本约束执行，历史问题随改动逐步收口。
   - `npm run lint:styles` 是硬门禁；本约束补充它查不到的间距、尺寸、字距、行高等软口径。细节见 [`frontend-style.md`](../.agents/lint/frontend-style.md)。
   - 现状：原始数据已收敛到 `visual-materials.css`（80 色 + 75 长度 + 角度/百分比 + 行高/字距/时长/层级/字重/字体族，共 201 条），`tokens.css` 只做语义/组件组合；尺寸已收口到 `--px-*`（尺寸基线 0），软口径字面量基线 **332 → 63**（余间距/焦点偏移/层级/展示行高），只降不增。
6. **页面版式**：页头只放身份信息（图标 / 标题 / 标题后缀 / 只读状态），返回类按钮放内容区首行；顶部指标用 `KpiCard`；正文只有三档字号（标题 18 / 正文 16 / 标签 14）且只有标题加粗。详见 [`layout.md`](../.agents/rules/frontend/layout.md)。
