# sidebar · 主题样式与排版口径

> 归属：L1 共享组件 `frontend/src/shared/components/AppSidebar.vue`（模块不许改）｜ 类型：全局组件样式口径
> 代码真相源：`frontend/src/shared/components/AppSidebar.style.css`、`frontend/src/shared/styles/tokens.css`、`frontend/src/shared/components/sidebarNavConfig.ts`
> 机器校验：`frontend/tests/shared/p0/sidebarTypography.spec.ts`（P0）
> 上级约束：根 `AGENTS.md`、`frontend/AGENTS.md`、doodle-craft（`references/components/layout.md` §3）｜ 规格：`openspec/changes/sidebar-typography-tokens`

## 1. 结构

`aside.sidebar`＝品牌区 `.sidebar__header` ＋ 导航 `nav.sidebar__nav`（分组 → 一级项 / 二级项）＋ 底栏 `.sidebar__footer`（账号卡 ＋ 折叠开关）＋ 右缘拖拽条 `.sidebar__resizer`。

导航数据只有一个真相源：`sidebarNavConfig.ts` 的 `NAV_CATEGORIES`（分组、入口、图标、徽标）与 `MOD_COLORS`（入口 → 模块色）。样式只负责呈现，不在模板里写颜色或字号。

## 2. 改哪个文件

| 要改的东西 | 文件 | 说明 |
|---|---|---|
| 侧栏样式与排版令牌 | `frontend/src/shared/components/AppSidebar.style.css` | **唯一样式载体**（`scoped`）；令牌块在 `.sidebar` 顶部，消费规则在下方 |
| 字号 / 字重 / 颜色 / 行高 / 间距 / 圆角等基础令牌 | `frontend/src/shared/styles/tokens.css` | 只在确需新档位（如 `--app-size-18`）或新颜色原子时动；侧栏不得自造基础值 |
| 导航入口、分组、图标、入口配色 | `frontend/src/shared/components/sidebarNavConfig.ts` | `NAV_CATEGORIES` / `MOD_COLORS` 是导航数据的唯一真相源 |
| 模板结构（新增落点、折叠态、徽标位置） | `frontend/src/shared/components/AppSidebar.vue` | 只改结构与绑定，不写样式、颜色与字号 |
| 落点映射与解析值断言 | `frontend/tests/shared/p0/sidebarTypography.spec.ts` | 改字号 / 字重 / 落点时**必须**同步，否则 P0 红 |
| 字体文件与字族登记 | `frontend/public/fonts/fonts.css`、`frontend/public/fonts/**` | 换字体才需要动；字体名只准出现在 `fonts.css`、`tokens.css`、`shared/helpers/chartFont.ts` |

**不许动**：`frontend/src/modules/**` 与 `frontend/src/views/**` 下的任何 `.sidebar*` 选择器——侧栏是 L1，模块不得覆盖。

## 3. 排版令牌族

侧栏排版的唯一入口，声明在 `.sidebar` 作用域顶部（**不入 `tokens.css`、不提升为 `:root`**），与 `--sidebar-line` / `--sidebar-group-*` 同族。侧栏文本规则的 `font-family` / `font-size` / `font-weight` / `color` / `line-height` / `letter-spacing` **只准**引用这一族。

| 组 | 令牌 | 值 | 消费落点 |
|---|---|---|---|
| 字族 | `--sidebar-font-brand` | `var(--app-font-brand)` 字酷飞扬 | 品牌标题 |
| 字族 | `--sidebar-font-ui` | `var(--app-font)` 鸿蒙黑体 | 其余全部侧栏文本 |
| 字号 | `--sidebar-size-brand` | 24px | 品牌标题 |
| 字号 | `--sidebar-size-nav` | 18px（`--app-size-18`，全站唯一消费点） | 一级导航项与标签 |
| 字号 | `--sidebar-size-user` | 16px | 底栏账号名 / 账号行 |
| 字号 | `--sidebar-size-mark` | 20px | 折叠箭头字形 |
| 字号 | `--sidebar-size-sub` | 16px | 二级导航标签 |
| 字号 | `--sidebar-size-group` | 16px | 分组标题 |
| 字号 | `--sidebar-size-badge` | 16px | 徽标 / 开发中徽标 |
| 字号 | `--sidebar-size-meta` | 16px | 在线状态 / 退出按钮 / 折叠图标 / 折叠开关 |
| 字重 | `--sidebar-weight-brand` | 400 | 品牌标题 |
| 字重 | `--sidebar-weight-group` | 400 | 分组标题 |
| 字重 | `--sidebar-weight-nav` | 500 | 一级导航项与标签 |
| 字重 | `--sidebar-weight-nav-active` | 600 | 一级导航当前项 |
| 字重 | `--sidebar-weight-footer` | 400 | 底栏账号区（admin / 在线 / 退出 / 折叠态退出） |
| 字重 | `--sidebar-weight-item` | 700 | 徽标 / 折叠箭头 |
| 字重 | `--sidebar-weight-item-active` | 800 | 折叠开关 |
| 字重 | `--sidebar-weight-meta` | 600 | 开发中徽标 |
| 颜色 | `--sidebar-color-text` | `var(--app-text-primary)`（= `--ink`） | 文本、图标描边、徽标字 |
| 颜色 | `--sidebar-color-group` | `var(--app-text-secondary)` | 分组标题（三组会被渐变覆盖） |
| 颜色 | `--sidebar-color-status` | `var(--app-status-success-text)` | 「● 在线」 |
| 颜色 | `--sidebar-color-on-danger` | `var(--app-bg-card)` | 退出按钮 / 折叠态退出图标 |
| 颜色 | `--sidebar-color-danger-text` | `var(--app-status-danger-text)` | 「开发中」徽标文字与描边 |
| 行高 | `--sidebar-lh-tight` / `-icon` / `-badge` / `-badge-dev` | 1.25 / 1 / 16px / 15px | 标签 / 字形 / 徽标 / 开发中徽标（后两者为登记例外） |
| 字距 | `--sidebar-tracking-brand` / `-none` / `-group` / `-badge` | -0.02em / 0 / 0.06em / 0.03em | 品牌区 / 品牌标题与开发中徽标 / 分组标题 / 徽标 |

## 4. 落点表（14 个文本落点）

每个落点**显式**声明字号与字重，不靠继承。active 态只准换字重，不准换字号。

| 落点 | 字号 | 字重 |
|---|---|---|
| `.brand-title` 品牌标题 | brand 24 | brand 400 |
| `.sidebar__group-label` 分组标题 | group 16 | group 400 |
| `.sidebar-menu__item` 一级导航项 | nav 18 | nav 500（current 600） |
| `.sidebar-menu__label` 一级导航标签 | nav 18 | nav 500（current 600） |
| `.sidebar-menu__item--sub .sidebar-menu__label` 二级导航 | sub 16 | item 700 |
| `.sidebar-menu__badge` 徽标 | badge 16 | item 700 |
| `.sidebar-menu__badge--dev` 开发中徽标 | badge 16 | meta 600 |
| `.sidebar-menu__chevron` 折叠箭头 | mark 20 | item 700 |
| `.sidebar__user-display` 底栏账号行 | user 16 | footer 400 |
| `.sidebar__user-name` 账号名 | user 16 | footer 400 |
| `.sidebar__user-status` 在线状态 | meta 16 | footer 400 |
| `.logout-btn` 退出按钮 | meta 16 | footer 400 |
| `.sidebar__icon-logout` 折叠态退出图标 | meta 16 | footer 400 |
| `.sidebar__toggle` 折叠开关 | meta 16 | item-active 800 |

> 字重 500 在鸿蒙字库里没有真字重（只有 400 / 600 / 700），实际按 400 渲染 + `font-synthesis: weight`；观感即「常规体」。这是需求方看过对比图后选定的效果，不是缺陷。

## 5. 颜色与状态

- **底色** `--paper`（暖白纸面），右缘 `2.5px solid var(--ink)`；品牌区与底栏各有同款实线分隔。
- **未激活项**：透明底、墨色字、2.5px 透明框。
- **hover**：`color-mix(in srgb, var(--sidebar-yellow) 28%, transparent)`、微倾 `-0.4deg`。
- **active**：底 `--sidebar-yellow`（= `--comp-sidebar-yellow`，落到 `--app-highlight` 或 `--c-dashboard`）、2.5px 墨框、硬影 `3px 3px 0 0 <模块色>`、微倾 `-0.8deg`、字重 600。
- **图标方盒** `22×22`（二级 `18×18`）、2px 墨框、底色 = 该入口的 `--mod-color`（`MOD_COLORS` 决定，active / hover 都不改回白底）。
- **分组标题渐变**：三组各一色相（数据 `--c-workflow`、AI任务 `--c-case`、运营 `--c-ops`），`color-mix` 压入墨色后再 `background-clip: text`，并加 `0.35px` 墨色描边保边——**这是对比度约束**（直铺模块色对纸面只有 1.49 / 1.68 / 3.47 : 1），不是审美选择。
- **退出按钮**：`--sidebar-red` 实心底 + 墨框 + 扁平硬影，文字 `--sidebar-color-on-danger`。

## 6. 几何

| 项 | 值 |
|---|---|
| 宽度 | `var(--side-w)`：默认 260px，可拖拽 180–360，折叠 64px；`228px` 只是 JS 初始化前的兜底 |
| 品牌区高度 | `--app-topbar-h`（86px），与主区页头底边对齐 |
| 导航区内边距 | `12px 10px`，纵向滚动只在这里 |
| 一级项 | `min-height: 46px`、`padding: 10px 12px`、`margin-bottom: 6px`、圆角 `2px` |
| 二级项 | `min-height: 34px`、`padding: 6px 10px`，左侧 `2.5px` 墨线缩进 |
| 底栏账号卡 | `margin: 10px`、`padding: 12px`、白底、2px 纸角、青绿硬影 |

## 7. 红线

- **L1 归属**：模块**禁止**给 `.sidebar*` 写样式；侧栏只有一个样式载体 `AppSidebar.style.css`（`scoped`）。
- **令牌不外泄**：`--sidebar-*` 只在 `.sidebar` 内声明；**禁止**提升到 `:root` 或塞进 `tokens.css`。
- **不直取 T0**：侧栏文本规则**禁止**直接引用 `--app-size-*` / `--app-text-*` / `--app-font*`，**禁止**写字面量；唯一例外是第 3 节登记的行高与字距。
- **不靠继承**：新增文本节点必须显式声明字号与字重，并先在「落点表」登记；漏登记会被 P0 用例拦下。
- **字体族**：只允许 `var(--app-font)` 与 `var(--app-font-brand)`；字体名只准出现在 `public/fonts/fonts.css`、`tokens.css`、`shared/helpers/chartFont.ts`。退出按钮必须显式声明 `font-family`——Element Plus 的 `.el-button` 没有这条声明，原生 `button` 会走浏览器兜底的 Arial。
- **同组不同色**：同一分组内的入口**禁止**同色（`sidebarNavConfig.spec.ts` 有断言）。
- **渐变只给分组标题**：不得扩散到导航项、徽标或正文。
- **不用装饰**：侧栏不挂 `PaperDoodles`、不铺纹理。
- **不动行为**：路由、鉴权、折叠、拖拽调宽、退出确认逻辑都不在样式变更范围内。

## 8. 怎么改

| 想改什么 | 改哪里 | 要不要同步用例 |
|---|---|---|
| 侧栏整体换字体 | `--sidebar-font-ui`（须是已登记字族） | 不用（只校验允许集合） |
| 一级导航字号 | `--sidebar-size-nav` | **要**：`ROLES` 里那行期望 px |
| 某个落点字重 | 对应 `--sidebar-weight-*` | **要**：期望字重 |
| 侧栏文字颜色 | 对应 `--sidebar-color-*` | 不用（只校验取值族） |
| 新增一个文本落点 | 先改 spec 落点表 + `ROLES` + 本文第 4 节，再写规则 | **要** |
| 改字号档位（如 18 → 20） | `--sidebar-size-nav` 指回 `--app-size-lg` | **要**，且要决定 `--app-size-18` 是否还有消费方 |

## 9. 快速验证

```bash
cd frontend
node tests/check-style-gates.mjs            # 字号下限 / 令牌引用完整性 / 几何尺度
npx vitest run --project "shared/p0"        # 14 个落点的映射与解析值
npx vue-tsc --noEmit
```

