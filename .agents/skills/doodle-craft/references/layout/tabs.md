# 页签 `AppTabs` `.ac-tabs` / `FilterTabs` `.filter-tab`

内容区的横向切换器，两种外形同一逻辑：`AppTabs` 走 Element Plus tabs 骨架、把激活项压成柠黄小纸片；`FilterTabs` 用原生 `button`，未选近乎隐形、选中才浮出一圈墨框。识别点是「选中 = 柠黄/纸底 + 墨框，未选 = 灰字、无框」。

## 结构

- **AppTabs**：`.ac-tabs` › Element Plus 的 `el-tabs__header` / `el-tabs__nav` / `el-tabs__item`，隐藏 nav 下划线与激活 bar，激活项由 `.is-active` 接管
- **FilterTabs**：`.filter-tabs` › 多个 `.filter-tab`（原生 `button`），可带计数角标 `.filter-tab-count`
- 皮肤只在 `.wb-shell`（或 `.workflow-workbench`）内生效

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| AppTabs header 下边距 | `16px` |
| AppTabs item 圆角 / 内距 | `4px 8px` / `5px 14px` |
| AppTabs 字 | `16px` / `700` / 行高 `1.4` |
| AppTabs 未激活字 | `#6b6b74`，hover 转 `#1e1e24` |
| AppTabs 激活 | 底 `#f7c948` + `2px solid #1e1e24` 墨框 |
| AppTabs nav 间距 / 过渡 | `gap: 4px` / `all 0.12s` |
| FilterTabs 未激活 | 底 `#f7f3e8` + `1px solid #f7f3e8`（近白，属占位）+ 圆角 `4px 10px 6px 8px` + 无阴影 |
| FilterTabs 激活 | 底 `#f3efe2` + `2px solid #1e1e24` |
| FilterTabs 字 / 内距 | `16px` / `700` / `#6b6b74`、`5px 14px` |
| FilterTabs 间距 | 容器 `gap: 4px`、项内 `gap: 6px` |
| FilterTabs 过渡 | `all 0.15s` |
| 计数角标 | `"Consolas", "Cascadia Mono", ui-monospace, monospace` / `16px` / `18×18` / 圆角 `4px 10px 6px 8px` |
| 角标内距 / 描边 | `0 5px` / `1px solid #f7f3e8` |

## 样式

```css
.wb-shell .ac-tabs .el-tabs__header {
  margin-bottom: 16px;
}
.wb-shell .ac-tabs .el-tabs__nav-wrap::after,
.wb-shell .ac-tabs .el-tabs__active-bar {
  display: none;
}
.wb-shell .ac-tabs .el-tabs__nav {
  display: flex;
  gap: 4px;
  border: none;
  padding: 0;
}
.wb-shell .ac-tabs .el-tabs__item {
  padding: 5px 14px;
  font-size: 16px;
  font-weight: 700;
  line-height: 1.4;
  color: #6b6b74;
  border: 2px solid transparent;
  border-radius: 4px 8px;
  height: auto;
  transition: all 0.12s;
}
.wb-shell .ac-tabs .el-tabs__item:hover {
  color: #1e1e24;
}
.wb-shell .ac-tabs .el-tabs__item.is-active {
  color: #1e1e24;
  background: #f7c948;
  border-color: #1e1e24;
}
.filter-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.filter-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 14px;
  font-family: inherit;
  font-size: 16px;
  font-weight: 700;
  color: #6b6b74;
  background: #f7f3e8;
  border: 1px solid #f7f3e8;
  border-radius: 4px 10px 6px 8px;
  box-shadow: none;
  cursor: pointer;
  transition: all 0.15s;
}
.filter-tab:hover {
  color: #1e1e24;
  border-color: #f3efe2;
}
.filter-tab.active {
  color: #1e1e24;
  background: #f3efe2;
  border-color: #1e1e24;
}
.filter-tab-count {
  display: inline-grid;
  place-items: center;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border: 1px solid #f7f3e8;
  border-radius: 4px 10px 6px 8px;
  background: #f3efe2;
  color: #1e1e24;
  font-family: "Consolas", "Cascadia Mono", ui-monospace, monospace;
  font-size: 16px;
  line-height: 1;
}
.filter-tab.active .filter-tab-count {
  background: #f7f3e8;
  border-color: #1e1e24;
}
@media (prefers-reduced-motion: reduce) {
  .wb-shell .ac-tabs .el-tabs__item,
  .filter-tab {
    transition: none;
  }
}
```

## 变体 / 状态

- **AppTabs**：未激活（灰字、透明框）→ hover（转墨字）→ `.is-active`（柠黄底 + 墨框）；切换动画整体关掉
- **FilterTabs**：未激活（纸底 + 同色占位框，看起来无框）→ hover（只变字色）→ `.active`（纸面底 + 2px 墨框）
- **角标态**：未激活角标纸面底 + 同名占位框；激活角标翻成纸底 + 墨框，跟所属 tab 反转
- **作用域变体**：`.device-workbench` 内把 FilterTabs 升级成 `2px` 实框 + 硬影，未选天蓝、选中柠黄
- **减动效**：`prefers-reduced-motion: reduce` 关掉两套过渡

## 约束

- 涂鸦皮肤只在 `.wb-shell`（或 `.workflow-workbench`）内生效；页面根忘带主题作用域会直接退化成出厂皮肤
- FilterTabs 用原生 `button`，选中态必须带 `aria-pressed`；AppTabs 交给 Element Plus 的 tab 语义
- 页签只切换同一层的内容块，不承担导航跳转；跳页用页头或侧栏
- 一套切换器只用一种外形：要么 `AppTabs`、要么 `FilterTabs`，不混排
- 计数角标是页签的一部分，不单独做成按钮
