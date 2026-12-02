## Why

侧栏 11 个文本角色的字体族 / 字号 / 字重 / 颜色目前直接摊在 `AppSidebar.style.css` 的 20 多处 T0 引用里：同一角色在两三个选择器里重复声明，二级导航的字重靠父级继承，徽标的行高与四处字距是字面量，退出按钮的字体则靠浏览器给 `button` 的兜底。结果是「侧栏用多大字、什么颜色、什么字体」不是被决定的，而是跟着全局 `body` 隐式漂移——2026-12-01 一天内主字体反转两次，侧栏跟着变了两次，且没有任何用例能发现这种漂移。需求方要求把当前侧栏排版定型，并且改一次就能改全侧栏。

## What Changes

- 在 `.sidebar` 作用域新增一套排版角色令牌：字族 2 档、字号 6 档、字重 5 档、颜色 5 档、行高 4 档、字距 4 档，作为侧栏排版的唯一入口。
- 14 个文本落点（品牌标题、分组标题、一级导航项 / 标签、二级导航标签、徽标、开发中徽标、折叠箭头、底栏用户名 / 用户展示、在线状态、退出按钮、折叠退出控件、折叠开关）改为只消费令牌层：`font-family` / `font-size` / `font-weight` / `color` / `line-height` / `letter-spacing` 不再直取 `--app-*`，也不再写字面量。
- 每个落点显式声明字号与字重，取消「二级导航靠继承父级 700 / active 800」的隐式链路。
- 徽标两个固定像素行高（16 / 15）、图标行高（1）与四档字距收进令牌，取值全部不变。
- 退出按钮补 `font-family: var(--sidebar-font-ui)`：Element Plus 按钮没有 `font-family` 声明，原先走浏览器给 `button` 的 Arial 兜底，是侧栏里唯一的「外来字」。
- 字族维持现状：侧栏 UI 文本与页面同用鸿蒙黑体（`var(--app-font)`），品牌标题用字酷飞扬（`var(--app-font-brand)`），不引入第二支笔。
- **一级导航字号与字重调整（需求方 2026-12-02 指定）**：20px / 700 → **18px / 500**，当前项 600。为此在 T0 字号刻度新增一档 `--font-size-18: 18px`（`--app-size-18` 别名），并给侧栏加两个只服务一级导航的字重令牌（`--sidebar-weight-nav` 500 / `--sidebar-weight-nav-active` 600）。
- 新增 P0 源码门禁用例：令牌齐备、落点 → 令牌映射固定、侧栏排版声明只允许 `var(--sidebar-*)`、无悬空 `--sidebar-*`，字族只允许落在登记的两支 `--app-font*` 上。
- **除一级导航与退出按钮外零视觉变化**：其余落点的字号 / 字重 / 颜色 / 行高 / 字距令牌值等于改动前的计算值；退出按钮由 Arial 兜底改为与侧栏其余文本同字。
- 不改：字体族、字体文件与 `@font-face` 登记、侧栏几何 / 配色 / 动效 / 交互、路由与接口。

## 关联文档

无 PRD 编号：需求方 2026-12-02 会话直接指定「约束侧栏导航的字体类型、大小、颜色，并把当前侧栏定型 + 统一管理」，随后指定一级导航 18px / 500；可验收契约即本变更的规格增量。

## Capabilities

### New Capabilities

- `frontend/sidebar-typography`: L1 侧栏排版的角色令牌层、落点显式声明规则、取值边界与门禁

### Modified Capabilities

- `frontend-l0-design-tokens`: 字号刻度增加「导航 18px」一档（`--font-size-18`），唯一消费点为 L1 侧栏一级导航

## Impact

- 代码：`frontend/src/shared/components/AppSidebar.style.css`（令牌块 + 14 处落点改消费 + 一级导航 18/500 + 退出按钮补字体）、`frontend/src/shared/styles/tokens.css`（新增字号原子 `--font-size-18` 与别名 `--app-size-18`）
- 用例：新增 `frontend/tests/shared/p0/sidebarTypography.spec.ts`（P0，随 `shared/p0` 自动纳入 vitest projects）
- 文档：`doodle-craft` 的 `references/components/layout.md` §3、`references/tokens.md` §1.4 字号表 / §1.5、`SKILL.md` 的字号与字体口径
- 影响面：字号原子新增一档，全站可用但不扩散；侧栏一级导航变小变细，其它页面字号不受影响
- 视觉代价：一级导航 20 → 18px、700 → 500，标签横向更松（`BUG单管理` 不再贴边），但字重 500 在鸿蒙字库里没有真字重（只有 400 / 600 / 700），实际按 400 渲染
- 回滚：`--sidebar-size-nav` 改回 `var(--app-size-lg)`、`--sidebar-weight-nav` 改回 700、当前项改回 800；`--font-size-18` / `--app-size-18` 若无人引用则一并删除
