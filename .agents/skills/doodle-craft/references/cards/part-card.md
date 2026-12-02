# 折角分栏卡 `.part-card`

一句话：一卡装「1 个主值 + 4–6 个小格」的结构化摘要；靠顶边图钉 + 右上 `40×40` 折角 + 三阶硬影识别。

## 结构
- 顶部图钉（`::before`，`12×12`，压在顶边正中）
- 右上折角（`::after`，`40×40`，`border-bottom-left-radius: 100%`）
- `.part-card__head`：标题行 = `.part-no`（编号块 `20×20`）+ `.part-card__title` + `.part-card__stamp`（右侧注记）
- `.part-card__hero`：主值行 = `.part-card__hero-label` + `.part-card__hero-value`
- `.part-card__row`：2 列网格，每行两个 `.part-card__cell`（`span` 标签 + `b` 值 + `em` 单位）

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `2px solid color-mix(in srgb, var(--part-accent, #f7c948) 42%, #f3efe2)`；卡底 `color-mix(in srgb, #1e1e24 4%, #f3efe2)` |
| 圆角 / 硬影 | 圆角 `2px`；三阶硬影 `4px 4px`（`42%`）/ `8px 8px`（`20%`）/ `12px 12px`（`8%`），纸色 `#f3efe2` 混 |
| 内距 / 最小高 | 高度 `height: 100%`；内容内距由各段给——标题行 `12px 16px`、主值行 `8px 16px`、单元格 `8px 16px` |
| 倾斜 | `transform: none`（这张卡不倾） |
| 图钉 | `12×12`，`top: -7px`、`left: 50%`、`translateX(-50%)`；`2px solid #1e1e24`，圆角 `50%`，底色 `var(--part-accent, #f7c948)` |
| 折角 | 右上 `40×40`，底色 `color-mix(in srgb, var(--part-accent, #f7c948) 28%, #f3efe2)`，左 / 下各 `2px` 同色描边，`border-bottom-left-radius: 100%` |
| 标题 / 编号 / 注记 | 标题 `16px` / 800、字距 `-0.01em`、`margin: 0`；编号块 `20×20`、文字 `12px` / 800、色 `var(--part-accent, #f7c948)`；注记 `14px` / 600、色 `#6b6b74`、字距 `0.08em`、`margin-right: 30px` 让开折角、`cursor: pointer` |
| 主值 / 单元格 | 主值 `24px` / 800、行高 `1`；单元格值 `16px` / 800、行高 `1.1`；两者都是渐变文字；标签 `14px` / 600、色 `#6b6b74`；单位 `em` 为 `14px` / 600、色 `#1e1e24`、无渐变 |
| 分隔线 | 标题行 / 主值行下边 `1px solid color-mix(in srgb, #1e1e24 12%, transparent)`；行与行之间、格与格之间 `8%` |
| 字体 | 标题 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；主值与单元格值用 `"App Num", "App Sans", "PingFang SC", sans-serif`；标签与单位用正文同字体 |

## 样式
```css
.part-card {
  position: relative;
  height: 100%;
  border: 2px solid color-mix(in srgb, var(--part-accent, #f7c948) 42%, #f3efe2);
  border-radius: 2px;
  background: color-mix(in srgb, #1e1e24 4%, #f3efe2);
  box-shadow:
    4px 4px 0 0 color-mix(in srgb, var(--part-accent, #f7c948) 42%, #f3efe2),
    8px 8px 0 0 color-mix(in srgb, var(--part-accent, #f7c948) 20%, #f3efe2),
    12px 12px 0 0 color-mix(in srgb, var(--part-accent, #f7c948) 8%, #f3efe2);
  transform: none;
}
.part-card .el-card__body {
  height: 100%;
  padding: 0;
  display: flex;
  flex-direction: column;
}
.part-card::before {
  content: "";
  position: absolute;
  top: -7px;
  left: 50%;
  width: 12px;
  height: 12px;
  border: 2px solid #1e1e24;
  border-radius: 50%;
  background: var(--part-accent, #f7c948);
  transform: translateX(-50%);
}
.part-card::after {
  content: "";
  position: absolute;
  top: 0;
  right: 0;
  width: 40px;
  height: 40px;
  background: color-mix(in srgb, var(--part-accent, #f7c948) 28%, #f3efe2);
  border-left: 2px solid color-mix(in srgb, var(--part-accent, #f7c948) 28%, #f3efe2);
  border-bottom: 2px solid color-mix(in srgb, var(--part-accent, #f7c948) 28%, #f3efe2);
  border-bottom-left-radius: 100%;
}
.part-card__head {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 12px 16px;
  border-bottom: 1px solid color-mix(in srgb, #1e1e24 12%, transparent);
}
.part-card__title {
  margin: 0;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: -0.01em;
}
.part-card__stamp {
  margin-left: auto;
  margin-right: 30px;
  color: #6b6b74;
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.08em;
  cursor: pointer;
}
.part-no {
  flex: 0 0 auto;
  width: 20px;
  height: 20px;
  color: var(--part-accent, #f7c948);
}
.part-no__text {
  font-size: 12px;
  font-weight: 800;
}
.part-card__hero {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 16px;
  border-bottom: 1px solid color-mix(in srgb, #1e1e24 12%, transparent);
}
.part-card__hero-label {
  color: #6b6b74;
  font-size: 14px;
  font-weight: 600;
}
.part-card__hero-value {
  font-size: 24px;
  font-weight: 800;
  line-height: 1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--part-accent, #f7c948) 48%, #1e1e24) 0%,
    color-mix(in srgb, var(--part-accent, #f7c948) 30%, #1e1e24) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--part-accent, #f7c948) 30%, #1e1e24);
  -webkit-text-fill-color: transparent;
}
.part-card__row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  flex: 1;
}
.part-card__row + .part-card__row {
  border-top: 1px solid color-mix(in srgb, #1e1e24 8%, transparent);
}
.part-card__cell {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
  padding: 8px 16px;
}
.part-card__cell + .part-card__cell {
  border-left: 1px solid color-mix(in srgb, #1e1e24 8%, transparent);
}
.part-card__cell span {
  color: #6b6b74;
  font-size: 14px;
  font-weight: 600;
}
.part-card__cell b {
  font-size: 16px;
  font-weight: 800;
  line-height: 1.1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--part-accent, #f7c948) 48%, #1e1e24) 0%,
    color-mix(in srgb, var(--part-accent, #f7c948) 30%, #1e1e24) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--part-accent, #f7c948) 30%, #1e1e24);
  -webkit-text-fill-color: transparent;
}
.part-card em {
  margin-left: 2px;
  color: #1e1e24;
  -webkit-text-fill-color: #1e1e24;
  background-image: none;
  font-size: 14px;
  font-style: normal;
  font-weight: 600;
}
```

## 变体
- 2×2 网格：两条 `.part-card__row`，每行两格，行间 `8%` 墨色分隔线。
- 2×3 网格：复制第三条 `.part-card__row`，格与格之间由 `.part-card__cell + .part-card__cell` 的 `1px` 左边线分隔。
- 省主值行：去掉 `.part-card__hero`，只留标题行 + 网格，用于只有小格的卡。
- 换色：`--part-accent`（默认 `#f7c948`）一支色同时驱动描边、三阶硬影、折角、编号块与主值 / 单元格的渐变文字。
- 注记状态：`.part-card__stamp` 始终可点（`cursor: pointer`），右移 `30px` 给折角让位；折角是装饰，不占交互区。
- 用法边界：1 个主值 + 4–6 个小格；只有一两个字段时不要用（网格会空一半）。

## 交互与可达性
- 卡片本体不倾斜、不位移，没有 hover 位移与过渡。
- 注记可点时键盘必须能到达：`outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 图钉与折角是纯装饰（伪元素），不接收点击，也不需要焦点。
- 渐变文字只用于主值与单元格值，标签与单位保留实色，保证低对比度环境下仍可读。
- `:active` / `:disabled` 没有单独样式；可点时按下归零（不再位移）。无 transition，`prefers-reduced-motion: reduce` 下无需降级。
