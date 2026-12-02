# 侧栏退出按钮 `.logout-btn`

一句话：侧栏底栏那枚红色退出键——红底 `#f56b6a` + 纸白字 `#f7f3e8` + `2px` 墨框 + 硬影，是整条侧栏里唯一一支红色实心按钮；折叠态只剩同一套配色的图标方块。

## 结构

- `.sidebar__footer`（侧栏底栏：纵向 `flex`、`flex-shrink: 0`、`border-top: 2.5px solid #1e1e24`）› 账号名 / 在线状态两行文本 + 退出控件
- 展开态：文字按钮「退出」——单层 `button.logout-btn`，只装文字
- 折叠态：同一枚按钮只留图标（不加文字、不加徽标），行高压到 `1` 让图标在方格里居中
- 图标来源与侧栏其它图标一致，不另起一套尺寸；按钮本身不内嵌计数

## 尺寸与取值

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `padding: 4px 12px`（不设固定高度：高度由内边距 + 行高决定） |
| 圆角 / 边框 | 圆角 `2px`；框 `2px solid #1e1e24` |
| 字号 / 字重 | `16px` / `400`；行高展开态 `1.25`、折叠图标 `1` |
| 字族 | `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |
| 默认态 | 底 `#f56b6a` · 字 `#f7f3e8` · 影 `2px 2px 0 0 #1e1e24` |
| hover / active / 焦点 | 不另设一档：保持默认外观（无位移、无第二层影），键盘焦点不被 `outline: none` 抹掉 |
| 所在底栏 | 侧栏展开宽 `260px`（可拖 `180–360`）、折叠宽 `64px`；底栏上框 `2.5px solid #1e1e24` |
| 对照档（侧栏底栏其它角色） | 账号名 `16px` / `400` / `#1e1e24`；在线状态 `16px` / `400` / `#2d7a31`；两者行高 `1.25` |

> 字族必须显式写死：Element Plus 的 `.el-button` 不带字族，原生 `button` 会落到浏览器 UA 的 Arial 兜底，成为侧栏里唯一的「外来字」。

## 样式

```css
.sidebar__footer {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  border-top: 2.5px solid #1e1e24;
}
.logout-btn {
  padding: 4px 12px;
  border: 2px solid #1e1e24;
  border-radius: 2px;
  background: #f56b6a;
  color: #f7f3e8;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  font-size: 16px;
  font-weight: 400;
  line-height: 1.25;
  box-shadow: 2px 2px 0 0 #1e1e24;
}
.logout-btn--icon {
  padding: 4px 12px;
  line-height: 1;
}
```

## 变体

- 展开态（文字）：`padding: 4px 12px` · 行高 `1.25` · 显示「退出」文字，宽度随底栏内容
- 折叠态（图标）：同一套底 `#f56b6a` / 字 `#f7f3e8` / 框 `2px solid #1e1e24` / 影 `2px 2px 0 0 #1e1e24`，只把行高压到 `1`、去掉文字；排进 `64px` 折叠栏
- 颜色变体：无——红底就是它的语义，不做灰底、不做描边白底
- 状态变体：无 hover / active 专属取值，不做翻转与抬升，避免抢走导航的注意力

## 约束

- 必须显式声明 `font-family`：漏写就会落 Arial 兜底，与侧栏其它文本不是一个字
- 必须显式声明 `font-size` 与 `font-weight`，不靠父级继承——侧栏其它角色用到 `500` / `600` / `700` / `800`，继承进来会把退出键的字重带偏
- 一个界面只出现一处退出入口：展开态与折叠态是同一个按钮的两个形态，不并存
- 不做 hover 位移 / 变色 / 加影：红色 + 硬影已是唯一识别点，再动会与导航项抢焦点
- 底栏的 `border-top: 2.5px solid #1e1e24` 由底栏承担，按钮自己不画上边线
- 键盘焦点不许 `outline: none`
