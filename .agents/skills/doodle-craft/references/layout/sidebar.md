# 侧栏 `AppSidebar` `.sidebar`

一级外壳左边的竖条：纸底、右边一道 2.5px 墨线，顶上 86px 品牌区（黄底小方块 + 手写品牌字），中间是可滚动导航，底部钉住账号与退出。识别点是「激活项柠黄底 + 彩笔硬影 + 微倾」，像一张贴在纸边的索引条。

## 结构

- `.sidebar` › `.sidebar__header`（品牌块 `.brand-mark` + `.brand-title`）+ `.sidebar__nav`（分组标题 `.sidebar__group-label` + 导航项 `.sidebar-menu__item`）+ `.sidebar__footer`（账号名、在线状态、退出按钮）
- 导航项内部：图标块 `.nav-ico`（子项 `.nav-ico--sub`）+ 文本 `.sidebar-menu__label` + 可选徽标 `.sidebar-menu__badge`（开发中 `.sidebar-menu__badge--dev`）/ 折叠箭头 `.sidebar-menu__chevron`
- 二级项：`.sidebar-menu__item--sub`，缩进、字号与字重降一档
- 退出按钮归按键类：完整造型（含必须显式声明的字族）见 [logout-button.md](../buttons/logout-button.md)

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 宽度 | 默认 `260px`；可拖拽 `180–360px`；折叠 `64px`；初始化前的兜底值 `228px` |
| 底色 / 右边框 | `#f3efe2` / `2.5px solid #1e1e24` |
| 品牌区高度 | `86px`，底部 `2.5px solid #1e1e24` 实线分隔 |
| 品牌块 | `28px × 28px`、`2.5px` 墨框、黄底 `#fcdc6b`、青绿硬影 `2px 2px 0 0 #4ecdc4` |
| 导航区内距 | `12px 10px`，`overflow-y: auto` |
| 导航项 | `min-height: 42px`、内距 `10px 12px`、圆角 `2px`、框 `2.5px solid transparent`、下边距 `6px` |
| 导航项字 | 一级 `18px` / `500`；二级 `16px` / `700`；分组标题 `16px` / `400` |
| 激活项 | 底 `#fcdc6b`、字 `#1e1e24`、字重 `600`、`2.5px` 实线描边、硬影 `3px 3px 0 0 <该入口彩笔色>`、微倾 `-0.8deg` |
| hover | 底 `color-mix(in srgb, #fcdc6b 28%, transparent)`、微倾 `-0.4deg` |
| 未激活文字 | `#1e1e24`（墨色本身，不换偏灰字色） |
| 图标块 | `22px × 22px`（子项 `18px × 18px`）、`2px` 墨框（子项 `1.5px`）、底 = 该入口彩笔色 |
| 徽标 | 内距 `2px 7px`、框 `1.5px`、底 `#f7f3e8`、字 `16px` / `700`、行高 `16px` |
| 开发中徽标 | 底 `#ffe9e8`、框与字 `#b23838`、字重 `600`、行高 `15px` |
| 折叠箭头 | `20px` / `700` / 行高 `1`、不透明度 `0.55` |

**侧栏排版表**（角色 → 字号 / 字重 / 颜色 / 行高，值即定稿）：

| 角色 | 字号 | 字重 | 颜色 | 行高 |
|---|---|---|---|---|
| 品牌标题 `.brand-title` | 24px | 400 | `#1e1e24` | 1.25 |
| 分组标题 `.sidebar__group-label` | 16px | 400 | `#6b6b74` | 1.25 |
| 一级导航 `.sidebar-menu__label` | 18px | 500 | `#1e1e24` | 1.25 |
| 一级导航当前项 | 18px | 600 | `#1e1e24` | 1.25 |
| 二级导航 | 16px | 700 | `#1e1e24` | 1.25 |
| 徽标 `.sidebar-menu__badge` | 16px | 700 | `#1e1e24` | 16px |
| 开发中徽标 | 16px | 600 | `#b23838`（底 `#ffe9e8`） | 15px |
| 折叠箭头 | 20px | 700 | `#1e1e24` | 1 |
| 底栏账号名 | 16px | 400 | `#1e1e24` | 1.25 |
| 在线状态 | 16px | 400 | `#2d7a31` | 1.25 |
| 退出按钮 | 16px | 400 | `#f7f3e8`（底 `#f56b6a`） | 1.25 |
| 折叠退出图标 | 16px | 400 | `#f7f3e8`（底 `#f56b6a`） | 1 |
| 折叠开关 `.sidebar__toggle` | 16px | 800 | `#1e1e24` | 1 |

**字距**：品牌区 `-0.02em`、其余标签 `0`、分组标题 `0.06em`、徽标 `0.03em`、开发中徽标 `0`。

**分组标题渐变**：三组各用一档笔色压深后做 `background-clip: text`（青 `#89cff0`、青绿 `#4ecdc4`、赭橙 `#b2710c`），外加 `-webkit-text-stroke: 0.35px color-mix(in srgb, #1e1e24 45%, transparent)`。

## 样式

```css
.sidebar {
  display: flex;
  flex-direction: column;
  width: 260px;
  min-width: 260px;
  max-width: 260px;
  height: 100%;
  background: #f3efe2;
  border-right: 2.5px solid #1e1e24;
  color: #1e1e24;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  overflow: hidden;
  position: relative;
  z-index: 2;
}
.sidebar__header {
  display: flex;
  align-items: center;
  flex-shrink: 0;
  height: 86px;
  box-sizing: border-box;
  padding: 0 14px;
  border-bottom: 2.5px solid #1e1e24;
}
.brand-mark {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  border: 2.5px solid #1e1e24;
  background: #fcdc6b;
  box-shadow: 2px 2px 0 0 #4ecdc4;
}
.brand-title {
  font-family: "App Brand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
  font-size: 24px;
  font-weight: 400;
  letter-spacing: 0;
  line-height: 1.25;
  color: #1e1e24;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.sidebar__nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 12px 10px;
}
.sidebar__group-label {
  padding: 0 10px 8px;
  font-size: 16px;
  font-weight: 400;
  letter-spacing: 0.06em;
  line-height: 1.25;
  text-transform: uppercase;
  color: #6b6b74;
  user-select: none;
}
.sidebar-menu__item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  box-sizing: border-box;
  min-height: 42px;
  padding: 10px 12px;
  margin-bottom: 6px;
  border: 2.5px solid transparent;
  border-radius: 2px;
  background: transparent;
  color: #1e1e24;
  font-family: inherit;
  font-size: 18px;
  font-weight: 500;
  text-align: left;
  cursor: pointer;
  position: relative;
}
.sidebar-menu__item:hover {
  background: color-mix(in srgb, #fcdc6b 28%, transparent);
  transform: rotate(-0.4deg);
}
.sidebar-menu__item.active {
  background: #fcdc6b;
  border: 2.5px solid #1e1e24;
  font-weight: 600;
  box-shadow: 3px 3px 0 0 var(--mod-color, #4ecdc4);
  transform: rotate(-0.8deg);
}
.nav-ico {
  width: 22px;
  height: 22px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: 2px solid #1e1e24;
  border-radius: 2px;
  background: var(--mod-color, #4ecdc4);
}
.nav-ico--sub {
  width: 18px;
  height: 18px;
  border-width: 1.5px;
}
.sidebar-menu__label {
  flex: 1;
  min-width: 0;
  font-size: 18px;
  font-weight: 500;
  line-height: 1.25;
  color: #1e1e24;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.sidebar-menu__item--sub .sidebar-menu__label {
  font-size: 16px;
  font-weight: 700;
}
.sidebar-menu__badge {
  flex-shrink: 0;
  margin-left: auto;
  padding: 2px 7px;
  border: 1.5px solid #1e1e24;
  border-radius: 2px;
  background: #f7f3e8;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.03em;
  line-height: 16px;
}
.sidebar-menu__badge--dev {
  padding: 1px 6px;
  background: #ffe9e8;
  border-color: #b23838;
  color: #b23838;
  font-weight: 600;
  letter-spacing: 0;
  line-height: 15px;
}
.sidebar-menu__chevron {
  flex-shrink: 0;
  margin-left: auto;
  font-size: 20px;
  font-weight: 700;
  line-height: 1;
  color: #1e1e24;
  opacity: 0.55;
}
.sidebar__footer {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  border-top: 2.5px solid #1e1e24;
}
.sidebar__user-name {
  font-size: 16px;
  font-weight: 400;
  color: #1e1e24;
}
.sidebar__user-status {
  font-size: 16px;
  font-weight: 400;
  color: #2d7a31;
}
```

## 变体 / 状态

- **宽度三态**：默认 `260px` / 拖拽区间 `180–360px` / 折叠 `64px`；`228px` 只是初始化前的兜底
- **导航项四态**：常态（透明底 + 透明框）→ `hover`（28% 柠黄底 + `-0.4deg`）→ `.active`（柠黄实底 + 墨框 + 彩笔硬影 + `-0.8deg`）→ 二级项（更小字号与图标块）
- **徽标两支**：普通计数徽标（纸底墨字）/ 开发中徽标（浅红底深红字）
- **折叠态**：宽度 `64px`，只留图标块；折叠开关与折叠退出图标各按排版表取值
- **图标机制**：导航图标用 Lucide——元素上标 `data-lucide`，初始化调 `window.lucide.createIcons()`；图标名与导航入口一一对应，图标块 `22×22`（子项 `18×18`）、`2px` 墨框、底 = 该入口的彩笔色

## 约束

- 表中每个角色各自显式声明 `font-size` 与 `font-weight`，**不靠继承**——否则二级导航、折叠箭头、折叠退出控件的字重会被父级带走
- 侧栏 UI 文本统一用 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`（与页面正文同一支字）；品牌标题单独用 `"App Brand", …`，不跟着导航文本换
- 本节里 `.brand-mark` / `.brand-title` 与页头同名但取值不同（`28×28` / `24px`）：这两条只在侧栏品牌区生效，作用域由父级给（页头版本见 [page-header.md](page-header.md)）
- 未激活文字就是墨色 `#1e1e24`，不要换成偏灰的字色
- 纵向滚动只在 `.sidebar__nav` 上（`overflow-y: auto`）；整条侧栏 `overflow: hidden`，二级别再开滚动
- 分组标题的渐变与字距按上面两条各自声明，不做一档通用渐变
- **减动效**：`prefers-reduced-motion: reduce` 只关 `transition`、没置 `transform: none`，所以减动效下微倾仍然生效；要真正静止得自己补 `transform: none`
- 退出按钮不在这里定义，指针见 [logout-button.md](../buttons/logout-button.md)；「开发中」徽标是导航态，不是按钮
