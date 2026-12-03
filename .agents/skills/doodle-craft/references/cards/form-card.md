# 大框表单卡 `.meeting-doodle`

一句话：一张单据式表单壳——`2.5px` 墨色外框 + 顶部实色胶带 + 单阶硬影 + `1.2deg` 倾，内放少量字段。

## 结构
- `.meeting-doodle`：卡片本体，宽 `100%`、`max-width: 420px`，内距 `24px`
- `.meeting-doodle__tape`：顶部居中胶带，`72×16`，跨出顶边 `8px`
- 内部字段：单列 3–5 个，字段本体样式不在本卡内

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `2.5px solid #1e1e24`；卡底 `#f7f3e8` |
| 圆角 / 硬影 | 圆角 `0`（不设 `border-radius`）；硬影 `4px 4px 0 0 #4ecdc4` |
| 内距 / 最小高 | `padding: 24px`；`width: 100%`、`max-width: 420px`；不设最小高 |
| 倾斜 | `1.2deg`（与撕纸卡的 `-1.2deg` 反向，读作"贴在对面"）；无 hover 回正 |
| 胶带 | `72×16`，`top: -8px`、`left: 50%`、`translateX(-50%) rotate(-2deg)`；实色 `#f7c948`，无描边、无渐变 |
| 字体 | 卡片标题 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；字段正文与其他控件同字体 |

## 样式
```css
.meeting-doodle {
  position: relative;
  width: 100%;
  max-width: 420px;
  padding: 24px;
  border: 2.5px solid #1e1e24;
  background: #f7f3e8;
  box-shadow: 4px 4px 0 0 #4ecdc4;
  transform: rotate(1.2deg);
}
.meeting-doodle__tape {
  position: absolute;
  top: -8px;
  left: 50%;
  width: 72px;
  height: 16px;
  background: #f7c948;
  transform: translateX(-50%) rotate(-2deg);
}
```

## 变体
- 倾斜方向：固定 `1.2deg`，与 [sketch-card.md](sketch-card.md) 的 `-1.2deg` 相反；同一屏里两者不要同向。
- 无胶带：去掉 `.meeting-doodle__tape`，只留墨框 + 硬影 + 倾斜，仍是单据观感。
- 字段数量：3–5 个单列字段；再多就换布局，`420px` 宽 + 倾斜会让人读错行。
- 硬影色：写死 `#4ecdc4`，不跟身份色走；换色也只换这一处实色。

## 交互与可达性
- 卡片是静态壳，没有 hover / active 位移与过渡，倾斜是静息值。
- 卡片本身不可点、不接收焦点；焦点落在内部字段上。
- 胶带是装饰：`pointer-events: none`，标记 `aria-hidden="true"`。
- `transform` 是静态旋转，没有动效，`prefers-reduced-motion: reduce` 下无需额外降级。
- 卡片不接收 hover / `:active` 反馈，也没有 `:disabled` 态。
