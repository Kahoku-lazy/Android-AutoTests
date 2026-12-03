# 全站基础按钮 `.el-button`

一句话：全站表单、页头、操作区共用的基础按钮——纸底 `#f7f3e8` + 1px 墨框是默认脸，唯一的 primary 用黄底 `#f7c948` + 2.5px 粗墨框把「主行动」一眼标出来；页头动作区的 `wb-btn` 另用一套 2px 框 + 语义变体承担 success / danger / sunset。

## 结构

- 单层：`button.el-button` › 文字（可带前置图标）；不放多余内层容器，尺寸由按钮自身控制
- `wb-btn` 同层：`button.wb-btn` › 图标 + 文字，语义变体靠追加 `wb-btn--primary` / `wb-btn--success` / `wb-btn--danger` / `wb-btn--sunset`
- 计数 / 徽标不内嵌进按钮，另用 Tag 标签承载，按钮只装一行文字（或一个图标 + 文字）

## 尺寸与取值

`.el-button`（全站默认）：

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `min-height: 32px` / `padding: 8px 15px` |
| 圆角 / 边框 | 圆角 `4px 8px`；默认框 `1px solid #1e1e24` |
| 字号 / 字重 | `20px` / `500`；页头按钮字重收紧到 `800` |
| 字族 | `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |
| 默认态 | 底 `#f7f3e8` · 字 `#1e1e24` · 框 `1px solid #1e1e24` |
| primary | 底 `#f7c948` · 框 `2.5px solid #1e1e24` · 字 `#1e1e24` · 字重 `700` · 影 `2px 2px 0 rgba(0, 0, 0, 0.06)` |
| primary hover | 底 `#fcdc6b` |
| active（所有按钮） | `transform: scale(0.97)`，过渡 `0.12s cubic-bezier(0.25, 0.1, 0.25, 1)` |
| 页头按钮收紧 | 字重 `800`、框 `2.5px`、内边距 `5px 14px`（高度、圆角、字族同基类） |
| 焦点 | 未单列专用取值：保留浏览器默认焦点环，不用 `outline: none` 抹掉 |
| 语义色 | `success` `#6bcb77` · `warning` `#f7c948` · `danger` / `error` `#b23838` · `info` `#89cff0`（success / danger / danger plain **不另设底 / 字色**，只要底色的场合走下面的 `wb-btn` 变体） |

`wb-btn`（页头与操作区）：

| 维度 | 取值 |
|---|---|
| 圆角 / 边框 | 圆角 `4px 8px`；框 `2px solid #1e1e24` |
| 字号 / 字重 | 字重 `700`；字号未单列，与同区 `.el-button` 一致（`20px`） |
| 默认态 | 底 `#f7f3e8` · 字 `#1e1e24` · 影 `2px 2px 0 rgba(0, 0, 0, 0.04)` |
| hover | 底 `#f7c948` + `transform: translate(1px, 1px)` |
| 尺寸 | 未单列高度 / 内边距：宽度与内边距跟随所在操作区（页头同一行用 `5px 14px`） |

## 样式

```css
.el-button {
  min-height: 32px;
  padding: 8px 15px;
  border: 1px solid #1e1e24;
  border-radius: 4px 8px;
  background: #f7f3e8;
  color: #1e1e24;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  font-size: 20px;
  font-weight: 500;
  transition:
    background-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1),
    border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1),
    transform 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}
.el-button--primary {
  border: 2.5px solid #1e1e24;
  background: #f7c948;
  color: #1e1e24;
  font-weight: 700;
  box-shadow: 2px 2px 0 rgba(0, 0, 0, 0.06);
}
.el-button--primary:hover {
  background: #fcdc6b;
}
.el-button:active {
  transform: scale(0.97);
}
.header-actions .el-button,
.wb-header .el-button {
  padding: 5px 14px;
  border-width: 2.5px;
  font-weight: 800;
}
.wb-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: #f7f3e8;
  color: #1e1e24;
  font-weight: 700;
  box-shadow: 2px 2px 0 rgba(0, 0, 0, 0.04);
  transition: transform 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}
.wb-btn:hover {
  background: #f7c948;
  transform: translate(1px, 1px);
}
.wb-btn--primary {
  background: #f7c948;
}
.wb-btn--success {
  background: #6bcb77;
}
.wb-btn--danger {
  border-color: #ffb5a7;
  background: #ffe9e8;
  color: #b23838;
}
.wb-btn--danger:hover {
  background: #f2c0bd;
}
.wb-btn--sunset {
  border-color: #d8a870;
  background: #f0c090;
  color: #fff;
}
.wb-btn--sunset:hover {
  background: #f5cda0;
}
.ai-workbench .el-button--primary {
  background: #e879f9;
}
```

## 变体

- `--primary`：底 `#f7c948`（`wb-btn--primary` 的 hover 底同为 `#f7c948`，只走 `translate(1px, 1px)` 位移）
- `--success`：底 `#6bcb77`，字仍 `#1e1e24`，框仍是 `2px solid #1e1e24`
- `--danger`：底 `#ffe9e8` · 字 `#b23838` · 框 `#ffb5a7` · hover `#f2c0bd`
- `wb-btn--sunset`：底 `#f0c090` · 框 `#d8a870` · 字 `#fff` · hover `#f5cda0`
- 页头收紧：字重 `800`、框宽 `2.5px`、内边距 `5px 14px`，底色不变（各自语义色保留）
- 作用域换主色：`.ai-workbench` 内 primary 底换成 `#e879f9`（其余取值同 primary，规则见上面样式块最后一条）

## 约束

- 一个操作区最多一个 primary；两个黄底主按钮等于没有主按钮
- 危险操作必须走确认（用 [confirm-button.md](confirm-button.md) 的确认按钮或确认弹窗），不得点一下直接执行
- 页头按钮保留各自的语义底色，不许压成统一白底；success / danger 只用来上语义色，要底色就用 `wb-btn` 变体
- 键盘焦点不许 `outline: none`；需要自定义焦点时与全站同一套（`2px` 环、`2px` 偏移）
- `wb-btn` 与 `.el-button` 不混用在同一行的同一语义位上：页头 / 操作区统一用 `wb-btn`，表单内统一用 `.el-button`
- 抽屉 / 弹窗底部动作区的取消与主行动不用这两个类，改用涂鸦按钮（[doodle-button.md](doodle-button.md)）
