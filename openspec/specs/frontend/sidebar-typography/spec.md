# frontend/sidebar-typography Specification

## Purpose

定义 L1 侧栏排版的单一入口：所有侧栏文本的字体族、字号、字重、颜色、行高与字距由一个具名令牌层决定，落点必须显式声明而不得依赖继承，并由源码门禁持续校验，使「改侧栏字体」是一次改一处、且有契约可守的动作。

## Requirements

### Requirement: Sidebar typography has a single role-token layer

`.sidebar`（`AppSidebar.style.css` 根规则）MUST 声明侧栏排版角色令牌族：`--sidebar-font-*` / `-size-*` / `-weight-*` / `-color-*` / `-lh-*` / `-tracking-*`。该族 MUST 只声明在 `.sidebar` 作用域，MUST NOT 进 `tokens.css` 或提升为 `:root`。侧栏文本规则的 `font-family` / `font-size` / `font-weight` / `color` / `line-height` / `letter-spacing` MUST 引用该族，SHALL NOT 直取 `--app-*`，也 SHALL NOT 书写字面量（令牌声明处与登记例外除外）。

#### Scenario: 改一处字号，全侧栏 UI 文本跟着走

- **WHEN** 把 `--sidebar-font-ui` 换成另一支已登记字族
- **THEN** 一级导航、二级导航、徽标、折叠箭头、底栏用户名与在线状态、退出按钮、折叠控件同时切换
- **AND** 品牌标题（`--sidebar-font-brand`）保持不变

#### Scenario: 令牌不外泄到全局

- **WHEN** 检索 `shared/styles/tokens.css` 与其它组件、模块样式
- **THEN** `--sidebar-font-*` / `--sidebar-size-*` / `--sidebar-weight-*` / `--sidebar-color-*` / `--sidebar-lh-*` / `--sidebar-tracking-*` 的声明命中数为 0（只在 `.sidebar` 内声明）

#### Scenario: 侧栏文本不再直取 T0

- **WHEN** 静态检索 `AppSidebar.style.css` 中 `.sidebar` 根规则以外的排版声明
- **THEN** `font-family` / `font-size` / `font-weight` / `color` / `line-height` / `letter-spacing` 的值全部形如 `var(--sidebar-*)`

### Requirement: Every sidebar text role declares size and weight explicitly

侧栏 14 个文本落点 MUST 在自己的选择器里显式声明 `font-size` 与 `font-weight`，MUST NOT 依赖父级继承。落点与令牌的映射 MUST 固定为下表；新增文本节点 MUST 先在本表登记落点与令牌，再写样式。

| 落点选择器 | 字号令牌 | 字重令牌 |
|---|---|---|
| `.brand-title` | `--sidebar-size-brand`（24） | `--sidebar-weight-brand`（400） |
| `.sidebar__group-label` | `--sidebar-size-group`（16） | `--sidebar-weight-group`（400） |
| `.sidebar-menu__item` | `--sidebar-size-nav`（18） | `--sidebar-weight-nav`（500） |
| `.sidebar-menu__label` | `--sidebar-size-nav`（18） | `--sidebar-weight-nav`（500） |
| `.sidebar-menu__item--sub .sidebar-menu__label` | `--sidebar-size-sub`（16） | `--sidebar-weight-item`（700） |
| `.sidebar-menu__badge` | `--sidebar-size-badge`（16） | `--sidebar-weight-item`（700） |
| `.sidebar-menu__badge--dev` | `--sidebar-size-badge`（16） | `--sidebar-weight-meta`（600） |
| `.sidebar-menu__chevron` | `--sidebar-size-mark`（20） | `--sidebar-weight-item`（700） |
| `.sidebar__user-display` | `--sidebar-size-user`（16） | `--sidebar-weight-footer`（400） |
| `.sidebar__user-name` | `--sidebar-size-user`（16） | `--sidebar-weight-footer`（400） |
| `.sidebar__user-status` | `--sidebar-size-meta`（16） | `--sidebar-weight-footer`（400） |
| `.logout-btn` | `--sidebar-size-meta`（16） | `--sidebar-weight-footer`（400） |
| `.sidebar__icon-logout` | `--sidebar-size-meta`（16） | `--sidebar-weight-footer`（400） |
| `.sidebar__toggle` | `--sidebar-size-meta`（16） | `--sidebar-weight-item-active`（800） |

Active 态 MUST 把一级导航字重换成 `--sidebar-weight-nav-active`（600），但 MUST NOT 改字号令牌；其它落点的 active 态 MAY 换字重，同样 MUST NOT 改字号。

#### Scenario: 一级导航为 18px / 500，当前项 600

- **WHEN** 读取侧栏一级导航项（仪表盘 / 平台助手 / 设备管理等）的计算样式
- **THEN** 默认态 `font-size` 18px、`font-weight` 500；当前项 `font-weight` 600
- **AND** 18px 取 `--font-size-18`（`--app-size-18` 别名），不写 `font-size` 字面量

#### Scenario: 二级导航不再继承字重

- **WHEN** 对比 active 与默认态的二级导航项
- **THEN** 两态的 `font-size` 与 `font-weight` 都由 `--sidebar-size-sub` / `--sidebar-weight-*` 解析得到
- **AND** 调整父级 `.sidebar-menu__item` 的字重不影响二级导航的默认态字重

#### Scenario: 落点表与代码一致

- **WHEN** 运行 P0 门禁用例
- **THEN** 14 个落点各自命中表中登记的字号令牌与字重令牌
- **AND** 任一落点缺失或换成别的令牌即失败

### Requirement: Sidebar typography values stay on the T0 scale

角色令牌的值 MUST 引用 T0 已登记令牌：字族取 `--app-font-brand` / `--app-font`，字号取 `--app-size-*` 且 MUST NOT 低于 16px，字重取 `--app-font-weight-*`，颜色取 `--app-text-*` / `--app-status-*`。登记例外：徽标两档固定像素行高（`--sidebar-lh-badge` 16px / `--sidebar-lh-badge-dev` 15px）、图标行高（`--sidebar-lh-icon` 1）与四档字距 MAY 保留字面量。本需求 MUST NOT 新增 `--color-*` 原子与字体族；字体族名 MUST 继续只出现在 `fonts.css` / `tokens.css` / `chartFont.ts`。

#### Scenario: 不新增颜色原子与字体族

- **WHEN** 检索 `tokens.css` 的 `--color-*` 声明与 `public/fonts/fonts.css` 的 `@font-face`
- **THEN** 声明数与改动前一致，差集为空

#### Scenario: 字号不低于刻度下限

- **WHEN** 检查角色字号令牌的值
- **THEN** 全部指向 `--app-size-*`，最小一档为 16px

#### Scenario: 徽标几何不变

- **WHEN** 读取改动前后普通徽标与开发中徽标的计算 `line-height`
- **THEN** 两者分别为 16px 与 15px，与改动前逐一相同

#### Scenario: 侧栏 UI 文本与页面同用鸿蒙黑体

- **WHEN** 读取侧栏导航项、徽标、折叠箭头、底栏账号区与退出按钮的计算 `font-family`
- **THEN** 首族为 `App Sans`（鸿蒙黑体），经 `--sidebar-font-ui` → `var(--app-font)` 提供，与页面正文同一支字
- **AND** 品牌标题为 `App Brand`（字酷飞扬），退出按钮不再回落到浏览器给 `button` 兜底的 Arial

### Requirement: The role layer is enforced by a source gate

`frontend/tests/shared/p0/sidebarTypography.spec.ts` MUST 断言四件事：① `.sidebar` 声明了落点表所需的全部令牌；② `.sidebar` 根规则以外的排版声明不含字面量、不直取 T0；③ 14 个落点各自命中登记的字号与字重令牌；④ 每个被引用的 `--sidebar-*` 都能在 `.sidebar` 内找到声明。该用例 MUST 落在 P0（由 `shared/p0` 的 vitest project 自动纳入），且 `npm run lint:styles` MUST 继续通过、不新增命中。

#### Scenario: 越界改动被拦

- **WHEN** 有人在 `.sidebar-menu__label` 里写入 `font-size: 22px` 或 `color: var(--app-text-secondary)`
- **THEN** 用例失败并报出该选择器

#### Scenario: 悬空令牌被拦

- **WHEN** 某条规则引用了未在 `.sidebar` 内声明的 `--sidebar-size-*`
- **THEN** 用例失败（该引用会在 computed-value 阶段静默失效）

#### Scenario: 门禁不阻断现有流水

- **WHEN** 运行 `npm run lint:styles` 与 `npm run test:p0`
- **THEN** 两者均通过，字号下限与 token 引用完整性无新增命中
