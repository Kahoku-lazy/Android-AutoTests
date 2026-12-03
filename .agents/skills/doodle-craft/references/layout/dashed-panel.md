# 虚线面板 `.lane-panel`

纸底上的一只浅墨虚线框：标题 + 数量、一条双波浪笔色线、若干 40px 高的条目。它把「一组同级条目 + 一个身份色」并排摊开，可两栏并列；通体**不倾斜**，手绘感只由虚线与波浪线提供。

## 结构

- `.lane-panel` › `.lane-panel__head`（`.lane-panel__title` + `.lane-panel__count`）+ `.lane-panel__waves`（`.lane-panel__wave--top` / `.lane-panel__wave--bottom`）+ 若干 `.lane-panel__lane`
- `.lane-panel__lane` › `.lane-panel__open`（文本 + `.lane-panel__lane-state`）+ 浮出的 `.lane-panel__actions`（两个 `.lane-panel__act`）；就地改名时该行换成 `.lane-panel__rename`
- 两栏并列时，两栏之间立一条 `role="separator"` 的虚线竖分隔

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 外框 | 纸底 `#f3efe2` · `1.5px dashed color-mix(in srgb, #1e1e24 38%, transparent)` · 圆角 `6px 10px` · 内距 `16px` · **四边闭合** |
| 分栏竖分隔 | `1.5px dashed` 同色浅墨竖线，`position: absolute; right: -12px; top: 0; bottom: 0`，落在两栏 `24px` 间距的**中线**（与面板右边框留 `12px`），拉满整列高度，`role="separator"` |
| 名称 | 标题 `14px` / 字重 `800` + 右侧数量 `12px` / `#6b6b74`（如「3 个」） |
| 双波浪线 | 内联 SVG，两条 `2.5px` 圆头波浪（`viewBox 96×18`）：上波 `var(--assistant-marker, #1f7a6a)`（身份色），下波 `#e879f9`（第二支彩笔）；`aria-hidden`，只做身份装饰 |
| 面板 / 条目间距 | 面板列 `gap: 8px`；波浪线距条目 `4px` |
| 倾斜 | **0°**：面板与条目都不做 rotate / hover 位移 |
| 条目 | `40px` 高 · `1px` 24% 墨框 · `14px` · 纸底 `#f7f3e8`；hover 转墨框；`:focus-within` 走 `#f7c948` 环 |
| 当前项 | 浅蓝填充 `color-mix(in srgb, #89cff0 40%, #f7f3e8)` + `2px solid #1e1e24`（**不叠加**笔色描边 + 硬影） |
| 条目动作 | 行内右侧浮出两个 `24px` 幽灵按钮（✎ 改名 / ✕ 删除）：`opacity: 0` → hover / `:focus-within` 显现，`@media (hover: none)` 常显，底色 `background: inherit` 跟随纸底 / 浅蓝底 |
| 就地改名 | 该行切成输入框（几何不变，`min-height: 38px`） |
| 条目内距 | 左右 `8px`，动作区右内距 `4px`、按钮间距 `2px` |

## 样式

```css
.lane-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  background: #f3efe2;
  border: 1.5px dashed color-mix(in srgb, #1e1e24 38%, transparent);
  border-radius: 6px 10px;
}
.lane-panel__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}
.lane-panel__title {
  margin: 0;
  color: #1e1e24;
  font-size: 14px;
  font-weight: 800;
}
.lane-panel__count {
  color: #6b6b74;
  font-size: 12px;
}
.lane-panel__waves {
  display: block;
  margin-bottom: 4px;
}
.lane-panel__wave {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 2.5;
}
.lane-panel__wave--top {
  stroke: var(--assistant-marker, #1f7a6a);
}
.lane-panel__wave--bottom {
  stroke: #e879f9;
}
.lane-panel__lane {
  position: relative;
  display: flex;
  align-items: stretch;
  min-height: 40px;
  padding: 0 8px;
  border: 1px solid color-mix(in srgb, #1e1e24 24%, transparent);
  border-radius: 2px;
  background: #f7f3e8;
}
.lane-panel__lane:hover {
  border-color: #1e1e24;
}
.lane-panel__lane:focus-within {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
.lane-panel__lane.is-current {
  background: color-mix(in srgb, #89cff0 40%, #f7f3e8);
  border: 2px solid #1e1e24;
}
.lane-panel__open {
  display: flex;
  flex: 1;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-width: 0;
  padding: 0;
  border: 0;
  background: transparent;
  color: #1e1e24;
  font: inherit;
  font-size: 14px;
  text-align: left;
  cursor: pointer;
}
.lane-panel__lane-state {
  flex: none;
  color: #6b6b74;
  font-size: 14px;
}
.lane-panel__actions {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  gap: 2px;
  padding-right: 4px;
  background: inherit;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.12s;
}
.lane-panel__lane:hover .lane-panel__actions,
.lane-panel__lane:focus-within .lane-panel__actions {
  opacity: 1;
  pointer-events: auto;
}
@media (hover: none) {
  .lane-panel__actions {
    opacity: 1;
    pointer-events: auto;
  }
}
.lane-panel__act {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border: 0;
  border-radius: 2px;
  background: transparent;
  color: #6b6b74;
  font-family: inherit;
  font-size: 14px;
  line-height: 1;
  cursor: pointer;
}
.lane-panel__act:hover {
  background: #fcdc6b;
  color: #1e1e24;
}
.lane-panel__act--danger:hover {
  background: #ffe9e8;
  color: #b23838;
}
.lane-panel__act:focus-visible {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
.lane-panel__rename {
  width: 100%;
  min-height: 38px;
  padding: 0;
  border: 0;
  background: transparent;
  color: #1e1e24;
  font: inherit;
  font-size: 14px;
}
.lane-panel__rename:focus-visible {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  .lane-panel__actions {
    transition: none;
  }
}
```

## 变体 / 状态

- **条目四态**：常态（`1px` 24% 墨框 + 纸底）→ `hover`（转墨框）→ `:focus-within`（`#f7c948` 2px 环）→ `.is-current`（浅蓝填充 + `2px` 墨框）
- **动作显隐**：默认 `opacity: 0` 且 `pointer-events: none`；行 hover / `:focus-within` 显现；`@media (hover: none)`（触屏）常显
- **动作两支**：✎ 改名（hover 柠黄底）/ ✕ 删除（hover 浅红底 `#ffe9e8` + 深红字 `#b23838`）
- **就地改名**：该行切成输入框（几何不变，`min-height: 38px`），Enter 提交、Esc 取消、失焦提交；空标题回落默认名
- **删除**：先 `ElMessageBox` 二次确认（见 [confirm-message-box.md](../dialogs/confirm-message-box.md)）；删当前项则切到剩余第一项，无剩余则新建一项
- **状态文案**：统一走一处映射：`idle 空闲 / running 进行中 / done 已完成 / cancelled 已取消 / interrupted 已中断`
- **单栏 / 两栏**：两栏时加虚线竖分隔（`role="separator"`），单栏不加

## 约束

- 判据：需要「一组同级条目 + 一个身份色」并列呈现、条目要能就地改名 / 增删时选它；条目是纯只读信息、或页面主体是一张表时不要用它
- 面板只承载「身份 + 条目 + 状态」三样；工具清单、编号、状态角标一律不上条目
- 倾斜恒为 **0°**：面板与条目都不做 rotate / hover 位移——虚线已经足够「手绘」，再倾斜会读成错位
- 面板与条目都不设第二层纵向滚动，滚动仍归内容区
- 动效只动颜色 / 边框色 / `opacity`，不做位移——这也是本形态不需要位移降级块的原因
- 双波浪线只是身份装饰：`aria-hidden`，不承载文字信息；上波取身份色，下波固定 `#e879f9`
