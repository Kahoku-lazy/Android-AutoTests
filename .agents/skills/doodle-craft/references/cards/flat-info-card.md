# 扁平信息卡 `.ks-hit`

一句话：列表里的一条结果、或卡片里再套的一层信息块；无影 + `1px` 细框 + `6px 10px` 圆角，靠"轻"来让层级低于外卡。

## 结构
- `.ks-hit`：单块容器，纵向 flex，内部按「标题 → 说明 → 元信息」的顺序自由排列
- 没有固定子模块，也没有装饰件（无图钉、无胶带、无折角）

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `1px solid color-mix(in srgb, #1e1e24 10%, transparent)`；底色 `#f7f3e8` |
| 圆角 / 硬影 | 圆角 `6px 10px`（左上 / 右下 `6px`，右上 / 左下 `10px`）；无阴影 |
| 内距 / 最小高 | 内距 `16px`；不设最小高 |
| 内部间距 | `gap: 8px`（纵向） |
| 字体 | 卡片标题 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；正文与其他控件同字体 |

## 样式
```css
.ks-hit {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  border: 1px solid color-mix(in srgb, #1e1e24 10%, transparent);
  border-radius: 6px 10px;
  background: #f7f3e8;
}
```

## 变体
- 列表条目：一条结果占一行，内距 `16px`、`gap: 8px` 不变，靠列表自身间距分隔。
- 卡内嵌套：放进 [app-card.md](app-card.md) 里时仍不加影，与外卡共用纸色 `#f7f3e8`，只靠这圈 `1px` 细框分层。
- 单形态：底色 `#f7f3e8` 与描边浓度 `10%` 写死，不换色、不改圆角；需要被一眼抓到时改用带硬影的卡。

## 交互与可达性
- 整块没有 hover / active 位移与过渡，鼠标只做定位，不做反馈。
- 整块可点时补 `outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 无装饰件，不需要 `aria-hidden`；内容顺序就是阅读顺序。
- `:active` / `:disabled` 没有单独样式；没有动效，`prefers-reduced-motion: reduce` 下无需降级。
