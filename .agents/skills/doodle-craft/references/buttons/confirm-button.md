# 确认按钮 `ConfirmButton`

一句话：危险 / 不可逆动作的「踩一脚刹车」按钮——点它不直接执行，先弹确认框；按钮本体自己不带配方，按 `doodle` 决定长成涂鸦红按钮还是 Element Plus 按钮。

## 结构

- `ConfirmButton` › 一个真实按钮 + 一个确认框（确认框由 `ElMessageBox` 承载，`type` 默认 `warning`）
- `doodle` 为真：渲染涂鸦按钮的 `danger` tone（`DoodleBtn tone="danger"`，结构见 [doodle-button.md](doodle-button.md)），子元素 = 文字（可带图标）
- `doodle` 为假（默认）：渲染 `el-button`，`$attrs` 全部透传（`type` / `size` / `plain` 等由调用方决定），子元素 = 文字
- 不内嵌图标装饰、不挂计数；确认框的标题 / 正文 / 确认文案由 props 提供

## 尺寸与取值

`doodle=true`（涂鸦红按钮）：

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `min-height: 32px` / `padding: 0 14px` |
| 圆角 / 边框 | 圆角 `2px`；框 `2.5px solid #1e1e24` |
| 字号 / 字重 | `20px` / `800`，行高 `1.25` |
| 默认态 | 底 `#f56b6a` · 字 `#fff` · 影 `3px 3px 0 0 #1e1e24` |
| hover | `transform: translate(-1px, -1px)` + 影 `4px 4px 0 0 #1e1e24` |
| active | `transform: translate(2px, 2px)` + 影 `1px 1px 0 0 #1e1e24` |
| 焦点 `:focus-visible` | `outline: 2px solid #f7c948` + `outline-offset: 2px` |
| 禁用 | 底 `#f3efe2` · 字 `#96918c` · 影 `3px 3px 0 0 #bbb` |
| 过渡 | `transform` / `box-shadow` 各 `0.12s cubic-bezier(0.25, 0.1, 0.25, 1)` |

`doodle=false`（Element Plus 按钮）：

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `min-height: 32px` / `padding: 8px 15px` |
| 圆角 / 边框 | 圆角 `4px 8px`；框 `1px solid #1e1e24` |
| 字号 / 字重 | `20px` / `500`，字族 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |
| 默认态 | 底 `#f7f3e8` · 字 `#1e1e24` |
| primary | 底 `#f7c948` · 框 `2.5px solid #1e1e24` · 字重 `700` · 影 `2px 2px 0 rgba(0, 0, 0, 0.06)` |
| active | `transform: scale(0.97)`，过渡 `0.12s cubic-bezier(0.25, 0.1, 0.25, 1)` |

接口：

| 属性 / 事件 | 取值与作用 |
|---|---|
| `message` | 确认框正文 |
| `title` | 确认框标题 |
| `confirmText` | 确认按钮文案 |
| `type` | 确认框类型，默认 `warning` |
| `doodle` | 为真渲染涂鸦红按钮，为假渲染 `el-button` 并把 `$attrs` 透传下去 |
| `disabled` | 禁用按钮：禁用态外观见上表，按钮不可点 |
| `confirm` | 事件：用户在确认框里点确认后触发 |
| `cancel` | 事件：用户取消（关框或点取消）后触发 |

## 样式

第一条规则块是 `doodle=true` 的涂鸦红按钮（完整几何，可单独抄），第二条是 `doodle=false` 的 Element Plus 基类：

```css
.doodle-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 32px;
  padding: 0 14px;
  border: 2.5px solid #1e1e24;
  border-radius: 2px;
  background: #f3efe2;
  color: #1e1e24;
  font-size: 20px;
  font-weight: 800;
  line-height: 1.25;
  box-shadow: 3px 3px 0 0 #1e1e24;
  cursor: pointer;
  transition:
    transform 0.12s cubic-bezier(0.25, 0.1, 0.25, 1),
    box-shadow 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}
.doodle-btn--danger {
  background: #f56b6a;
  color: #fff;
}
.doodle-btn:hover:not(:disabled):not(.is-disabled) {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 0 #1e1e24;
}
.doodle-btn:active:not(:disabled):not(.is-disabled) {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 0 #1e1e24;
}
.doodle-btn:focus-visible {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
.doodle-btn:disabled,
.doodle-btn.is-disabled {
  background: #f3efe2;
  color: #96918c;
  box-shadow: 3px 3px 0 0 #bbb;
  cursor: not-allowed;
}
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
```

## 变体

- `doodle=true`：涂鸦红按钮——底 `#f56b6a` · 字 `#fff` · 框 `2.5px solid #1e1e24` · 影 `3px 3px 0 0 #1e1e24`，hover 抬到 `4px 4px`、active 压到 `1px 1px`
- `doodle=false`：`el-button` 基类——底 `#f7f3e8` · 字 `#1e1e24` · 框 `1px solid #1e1e24`，具体语义色由透传的 `type` 决定
- 确认框类型：`type` 默认 `warning`，需要更重的语气时才改成别的类型，改了要在同一处集中改
- 禁用变体：两条分支都降到禁用外观（涂鸦分支底 `#f3efe2` / 字 `#96918c` / 影 `#bbb`），点击不弹框

## 约束

- 禁止 `window.confirm`；确认框统一走 `ElMessageBox`
- 破坏性动作必须经过这个组件（或同一个确认框）才能执行，不许点一次直接落库、直接删
- 确认框 `type` 默认 `warning`，不许随手换成 `info` 减弱风险提示
- 一个界面内按钮皮肤要统一：同一表单 / 同一浮层里 `doodle` 要么全真要么全假，不许一半涂鸦一半 EP
- 键盘焦点不许 `outline: none`；确认框的取消项必须能用键盘到达
- 同一动作不要既放一个确认按钮又放一个普通危险按钮，重复入口等于没确认
