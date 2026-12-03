# 胶带日志卡 `.thread-log__card`

一句话：一条一轮的流水条目，时间 + 一句话结果 + 右端状态；靠顶部 `56×14` 居中胶带与虚线皮肤识别，`0deg` 不倾斜。

## 结构
- `.thread-log__tape`：顶部居中胶带，`56×14`，跨出顶边
- `.thread-log__meta`：首行两端对齐 = `.thread-log__time`（时间）+ `.thread-log__state`（状态）
- `.thread-log__summary`：摘要一行，单行省略

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `1.5px dashed color-mix(in srgb, var(--assistant-marker, #1f7a6a) 70%, #f3efe2)`；卡底 `#f7f3e8` |
| 圆角 / 硬影 | 圆角 `6px 10px`；硬影 `4px 4px 0 0 color-mix(in srgb, var(--assistant-marker, #1f7a6a) 24%, transparent)`，hover 升到 `5px 5px`（`32%`） |
| 内距 / 最小高 | `padding: 16px`；`gap: 4px`；不设最小高 |
| 倾斜 | `0deg`，静止与 hover 都不倾斜，只做 `translate(-1px, -1px)` |
| 胶带 | `56×14`，`top: -8px`、`left: 50%`、`translateX(-50%)`；`1px solid color-mix(in srgb, var(--assistant-marker, #1f7a6a) 38%, transparent)`，实色底 `color-mix(in srgb, var(--assistant-marker, #1f7a6a) 26%, #f3efe2)` |
| 文字 | 时间 / 状态 `12px`、色 `#6b6b74`；摘要单行 `white-space: nowrap` + 省略号；整卡 `text-align: left` |
| 身份色 | `--assistant-marker` 默认 `#1f7a6a`，虚线描边、胶带、硬影三处都从它派生 |
| 字体 | 正文（时间 / 状态 / 摘要）用 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |

## 样式
```css
.thread-log__card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 4px;
  width: 100%;
  padding: 16px;
  border: 1.5px dashed color-mix(in srgb, var(--assistant-marker, #1f7a6a) 70%, #f3efe2);
  border-radius: 6px 10px;
  background: #f7f3e8;
  box-shadow: 4px 4px 0 0 color-mix(in srgb, var(--assistant-marker, #1f7a6a) 24%, transparent);
  text-align: left;
}
.thread-log__card:hover:not(:disabled) {
  transform: translate(-1px, -1px);
  box-shadow: 5px 5px 0 0 color-mix(in srgb, var(--assistant-marker, #1f7a6a) 32%, transparent);
}
.thread-log__tape {
  position: absolute;
  top: -8px;
  left: 50%;
  width: 56px;
  height: 14px;
  border: 1px solid color-mix(in srgb, var(--assistant-marker, #1f7a6a) 38%, transparent);
  background: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 26%, #f3efe2);
  transform: translateX(-50%);
}
.thread-log__meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}
.thread-log__time,
.thread-log__state {
  color: #6b6b74;
  font-size: 12px;
}
.thread-log__summary {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
```

## 变体
- 静息 / hover：静息 `4px 4px` 硬影（`24%`）且不位移；hover 抬 `translate(-1px, -1px)`，硬影变 `5px 5px`（`32%`）。
- disabled：`:disabled` 时不进入 hover 分支，不位移、不加影，只保留静息外观。
- 身份色换支：改 `--assistant-marker`（默认 `#1f7a6a`），虚线描边 `70%`、胶带描边 `38%`、胶带实色 `26%`、硬影 `24% / 32%` 全部跟着换。
- 摘要长度：始终单行省略；要放多行说明就换一张卡，不要在本卡里折行。
- 用法边界：一条一轮的流水；需要多列对齐时用表格，需要并排卡片网格时不要用它（虚线 + 胶带并排会吵）。

## 交互与可达性
- hover 只在 `:not(:disabled)` 时生效；没有过渡，位移与阴影瞬时切换。
- 整卡可点时用 `button` 元素承载，键盘可达：`outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 胶带是装饰：`pointer-events: none`，标记 `aria-hidden="true"`。
- `prefers-reduced-motion: reduce` 下取消 `translate` 位移，只保留阴影变化。
- 时间与状态是文本节点，不要只靠颜色区分状态，状态词本身要写出来。
- 按下（`:active`）时位移归零，不再抬起。
