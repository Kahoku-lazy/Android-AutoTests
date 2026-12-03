# 标签 `el-tag`

一句话：小号状态签——`12px` / `700` 的字贴在一块 `24px` 高、圆角 `3px 6px`、带 `1px` 状态色边框的浅色底片上。

## 结构

- `.el-tag`：单层盒子，高度、内边距、圆角、边框、字号全部挂在它上面
- 内部只有一行文字，水平居中
- 底色、字色、框色三者都由状态变体决定，没有独立的默认配色

## 尺寸与取值

| 维度 | 取值 |
| --- | --- |
| 高度 | `24px` |
| 内边距 | `0 9px` |
| 圆角 | `3px 6px` |
| 边框 | `1px solid`，颜色随状态 |
| 字号 | `12px` |
| 字重 | `700` |
| 底色 / 字色 / 框色 | 全部由状态变体给出（见下） |
| 默认 | 无独立默认配色，三个颜色位都随状态 |
| hover / focus / disabled | 来源未另设取值，沿用组件出厂 |

## 样式

```css
.el-tag {
  display: inline-flex;
  align-items: center;
  height: 24px;
  padding: 0 9px;
  border: 1px solid;
  border-radius: 3px 6px;
  font-size: 12px;
  font-weight: 700;
  line-height: 1;
}
```

## 变体

- 成功：底 `#c8f5d0`、字 `#2d7a31`、框取状态主色 `#6bcb77`。
- 失败：底 `#ffe9e8`、字 `#b23838`、框取状态主色 `#ffb5a7`。
- 锁定：底 `#f6eafe`、字 `#5b45a4`、框 `#a78bfa`（状态主色 `#c7b6f8`）。
- 等待：底 `#fff8e0`、字 `#826208`；来源未另给框色，框随字色。
- 离线：底 `#c9cacc`、字 `#6b6b74`；来源未另给框色，框随字色。

```css
.el-tag--success {
  border-color: #6bcb77;
  background: #c8f5d0;
  color: #2d7a31;
}

.el-tag--danger {
  border-color: #ffb5a7;
  background: #ffe9e8;
  color: #b23838;
}

.el-tag--locked {
  border-color: #a78bfa;
  background: #f6eafe;
  color: #5b45a4;
}

/* 不写框色时 1px solid 取 currentColor，即字色 */
.el-tag--waiting {
  border: 1px solid;
  background: #fff8e0;
  color: #826208;
}

.el-tag--offline {
  border: 1px solid;
  background: #c9cacc;
  color: #6b6b74;
}
```

## 实现注意

- 边框恒为 `1px solid`，只换颜色不换宽度——状态靠底色 + 字色 + 框色三件一起表达，缺一件就分不清。
- 三态各标了状态主色（成功 `#6bcb77`、失败 `#ffb5a7`、锁定 `#c7b6f8`）；主色不是底色，底色与字色是另一组取值，别拿主色直接当底色。
- 锁定态的框色 `#a78bfa` 与它的状态主色 `#c7b6f8` 不是一个值，不要合并成同一个。
- 等待 / 离线两态来源只给底 + 字，框色随字色；写 `border: 1px solid` 不指定颜色即取 `currentColor`。
- 圆角是双值 `3px 6px`，不是胶囊，也不跟页签、按钮的 `4px 8px` 混用。
