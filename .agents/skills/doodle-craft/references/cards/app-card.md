# 钉板卡 `.ac-card`

一句话：最通用的数据卡外壳，图表卡 / 表格卡 / 指标组都套在它里面；视觉上靠 1px 细描边 + `8px 14px` 纸角圆角 + 顶边那颗 14px 图钉识别。

## 结构
- `.ac-card`：卡片外壳，`padding: 16px`，内容层不限（图表 / 表格 / 指标组）
- `.ac-card__pin`：可选图钉，`14×14`，压在顶边正中（`top: -7px`），不参与布局、不响应点击

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `1px solid rgba(30, 30, 36, 0.1)`；可用 `var(--card-border, rgba(30, 30, 36, 0.1))` 换描边；卡底 `var(--card-bg, #f7f3e8)` |
| 圆角 / 硬影 | 圆角 `8px 14px`（左上 / 右下 `8px`，右上 / 左下 `14px`）；卡片本体无阴影；不要对称大圆角（`999px` / `50px` / `12px`），也不要四值展开 |
| 内距 / 最小高 | 内距 `16px`；不设最小高，高度由内容决定 |
| 图钉 | `14×14`，`top: -7px`、`left: 50%`、`translateX(-50%)`；`2px solid #1e1e24`，圆角 `50%`，底色默认 `#f7c948`，硬影 `1px 2px 0 0 rgba(30, 30, 36, 0.12)` |
| 字体 | 卡片标题 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；卡片大数字用 `"App Num", "App Sans", "PingFang SC", sans-serif` |

## 样式
```css
.ac-card {
  position: relative;
  box-sizing: border-box;
  overflow: visible;
  background: var(--card-bg, #f7f3e8);
  border: 1px solid var(--card-border, rgba(30, 30, 36, 0.1));
  border-radius: 8px 14px;
  padding: 16px;
}
.ac-card__pin {
  position: absolute;
  top: -7px;
  left: 50%;
  width: 14px;
  height: 14px;
  border: 2px solid #1e1e24;
  border-radius: 50%;
  background: var(--card-accent, #f7c948);
  box-shadow: 1px 2px 0 0 rgba(30, 30, 36, 0.12);
  transform: translateX(-50%);
  pointer-events: none;
}
```

## 变体
- 无图钉：只用 `.ac-card` 外壳，用于不需要"钉住"暗示的并排数据块。
- 图钉换色：改 `--card-accent`（默认 `#f7c948`）。
- 换纸底 / 换描边：传 `--card-bg`（默认 `#f7f3e8`）与 `--card-border`（默认 `rgba(30, 30, 36, 0.1)`）。
- 内容变体：图表卡 / 表格卡 / 指标组共用同一外壳，只换内部内容，外框、圆角、内距都不变。

## 交互与可达性
- 卡片本体不做 hover 位移、不加过渡（无倾斜，也就没有"回正"动作）。
- 卡片可点时键盘必须能到达：`outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 图钉是装饰件：`pointer-events: none`，标记 `aria-hidden="true"`。
- `overflow: visible` 是给图钉跨出顶边留的，不要改成 `hidden`。
- `:active` / `:disabled` 没有单独样式；可点时按下归零（不再位移）。无 transition，`prefers-reduced-motion: reduce` 下无需降级。
