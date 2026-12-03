# 涂鸦按钮 `DoodleBtn`

一句话：内容卡与浮层里的手绘实心按钮——墨色 2.5px 粗框 + 右下角 3px 硬影，按下时把硬影「踩平」；四个 tone 只换底色，不改几何。

## 结构

- 原生 `<button class="doodle-btn">` › 图标 + 文字（`gap: 6px`，居中排）；不套内层容器
- tone 由追加类承担：`paper`（默认，无追加类）/ `doodle-btn--teal` / `doodle-btn--yellow` / `doodle-btn--danger`
- 禁用两种写法等价：`:disabled` 属性或 `.is-disabled` 类
- 组件自包含样式，不依赖外层表单或弹窗提供尺寸

## 尺寸与取值

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `min-height: 32px` / `padding: 0 14px` |
| 圆角 / 边框 | 圆角 `2px`；框 `2.5px solid #1e1e24` |
| 字号 / 字重 | `20px` / `800`，行高 `1.25` |
| 图标与文字间距 | `gap: 6px` |
| 默认态（`paper`） | 底 `#f3efe2` · 字 `#1e1e24` · 影 `3px 3px 0 0 #1e1e24` |
| hover | `transform: translate(-1px, -1px)` + 影 `4px 4px 0 0 #1e1e24`（`:disabled` / `.is-disabled` 不响应） |
| active | `transform: translate(2px, 2px)` + 影 `1px 1px 0 0 #1e1e24` |
| 焦点 `:focus-visible` | `outline: 2px solid #f7c948` + `outline-offset: 2px` |
| disabled / `.is-disabled` | 底 `#f3efe2` · 字 `#96918c` · 影 `3px 3px 0 0 #bbb` · `cursor: not-allowed` |
| 过渡 | `transform` / `box-shadow` 各 `0.12s cubic-bezier(0.25, 0.1, 0.25, 1)` |

## 样式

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
.doodle-btn--teal {
  background: #4ecdc4;
}
.doodle-btn--yellow {
  background: #f7c948;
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
```

## 变体

- `paper`（默认，无追加类）：底 `#f3efe2` · 字 `#1e1e24`
- `teal`：底 `#4ecdc4`，字仍 `#1e1e24`，框与影同基类
- `yellow`：底 `#f7c948`，字仍 `#1e1e24`，框与影同基类
- `danger`：底 `#f56b6a` · 字 `#fff`，框与影同基类（危险动作的唯一实心红底按钮）
- 禁用变体：底统一回 `#f3efe2`、字 `#96918c`、影 `#bbb`（tone 的底色在禁用态被覆盖）
- 手稿皮肤作用域变体：`.sketch-kit` 内 `paper` / `danger` 改成虚线描边 + 无影，`yellow` / `teal` 保持实线 + 硬影，禁用态转浅灰虚线——规格见 [sketched-button.md](sketched-button.md)，在作用域内落地，不改本组件

## 约束

- 只用于内容卡操作区与浮层底部动作区：取消用 `paper`、主行动用 `yellow`；页头按钮与页面内表单主按钮不换成这个（走 [el-button.md](el-button.md)）
- 一个动作区最多一枚主行动（`yellow`）；`danger` 不当作主行动与 `yellow` 并排摆
- `disabled` 必须同时用 `:disabled` 属性并在点击回调里拦截，不能只靠 `.is-disabled` 的视觉
- 焦点不许省 `:focus-visible`，也不许 `outline: none`
- 硬影只许 `0` 模糊半径的一阶影，不许换成柔和投影
- 危险动作（删除、清空、不可逆提交）在浮层里先确认再执行，确认按钮用 [confirm-button.md](confirm-button.md)
