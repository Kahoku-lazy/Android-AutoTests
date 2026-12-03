# 错误内容块 `.bug-detail__body`

一句话：内容密集、需要被"单独圈出来"的正文块；浅红渐变底 + `6px 10px` 圆角 + `4px` 墨色硬影，正文压在上面。

## 结构
- `.bug-detail__body`：单块正文容器，内部直接放正文（多段文本 / 代码 / 日志），不再分层
- 没有子模块、没有装饰件；超过 `46vh` 时容器内部滚动

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `1.5px solid rgba(30, 30, 36, 0.24)`；底色 `135deg` 线性渐变，`#f56b6a` 18% → 6%（均与 `transparent` 混） |
| 圆角 / 硬影 | 圆角 `6px 10px`（左上 / 右下 `6px`，右上 / 左下 `10px`）；硬影 `4px 4px 0 0 #1e1e24` |
| 内距 / 最大高 | `padding: 8px`；`max-height: 46vh`，超出 `overflow: auto` |
| 字号 / 行高 | `14px`、行高 `1.7` |
| 外边距 | `margin: 0` |
| 字体 | 正文用 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |

## 样式
```css
.bug-detail__body {
  box-sizing: border-box;
  margin: 0;
  padding: 8px;
  max-height: 46vh;
  overflow: auto;
  background: linear-gradient(
    135deg,
    color-mix(in srgb, #f56b6a 18%, transparent),
    color-mix(in srgb, #f56b6a 6%, transparent)
  );
  border: 1.5px solid rgba(30, 30, 36, 0.24);
  border-radius: 6px 10px;
  box-shadow: 4px 4px 0 0 #1e1e24;
  font-size: 14px;
  line-height: 1.7;
}
```

## 变体
- 内容长度：`46vh` 以内自然铺开，超过则在块内滚动，块本身不随内容长高。
- 单形态：红底 `#f56b6a` 的 `18% → 6%`、`1.5px` 描边、`6px 10px` 圆角、`4px 4px` 硬影都写死，不做换色。
- 用法边界：只给需要被圈出来的密集正文；普通说明不要套它（红底 + 硬影会把层级抬得比卡片还高）。

## 交互与可达性
- 块本身不可点，没有 hover / active / 位移与过渡。
- 块可滚动时键盘要能滚到：给 `tabindex="0"` 与 `aria-label`，`outline: 2px solid #f7c948; outline-offset: 2px`。
- 红底是用来"圈出来"的视觉标记，正文自己承担语义，不要只靠底色表达错误。
- `box-sizing: border-box` 保证 `padding: 8px` 不撑破 `max-height: 46vh`。
- 块不可点，`:active` / `:disabled` 都不适用，也没有动效；`prefers-reduced-motion: reduce` 下无需降级。
