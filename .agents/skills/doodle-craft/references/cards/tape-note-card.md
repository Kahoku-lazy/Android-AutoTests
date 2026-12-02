# 胶带便签卡 `.sop-card`

一句话：便签式入口——名称 + 两行说明 + 底部一排同尺寸槽位；靠 `88×26` 半透明胶带 + `2px` 虚线外框识别，静息无影。

## 结构
- `.sop-card__tape`：顶部居中胶带，`88×26`，跨出顶边 `12px`
- `.sop-card__name`：名称，20px 单行省略
- `.sop-card__line`：说明行，14px 单行省略，最多两行
- `.sop-card__trail`：底部动作行，`gap: 8px`、`margin-top: 16px`
- `.sop-card__block`：与动作同尺寸的占位块，第三块用，无文字、无交互

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 列宽 | 固定 `280px`：网格写 `repeat(auto-fill, 280px)`，不要用 `minmax(280px, 360px)`（会把单卡拉宽、右侧空一片） |
| 外框 | `2px dashed color-mix(in srgb, #1e1e24 32%, transparent)`；卡底 `#f7f3e8` |
| 圆角 / 硬影 | 圆角 `6px 10px`；静息无影，hover 才出 `3px 3px 0 0 color-mix(in srgb, var(--assistant-marker, #1f7a6a) 28%, transparent)` |
| 内距 / 最小高 | `padding: 32px`；`gap: 8px`；不设最小高 |
| 倾斜 | 默认 `-0.8deg`；`[data-tilt="1"]` 为 `0.6deg`；`[data-tilt="2"]` 为 `-0.3deg`；hover 回 `0deg` 并 `translate(-2px, -2px)` |
| 胶带 | `88×26`，`top: -12px`、`left: 50%`、`translateX(-50%) rotate(-2deg)`；圆角 `2px`，**无描边**；半透明身份色自浅向下渐隐（`42% → 14%`，`transparent` 收尾） |
| 名称 / 说明 | 名称 `20px` / 800、行高 `1.25`、色 `#1e1e24`、单行省略；说明 `14px` / 行高 `1.5`、色 `#6b6b74`、单行省略 |
| 动作槽位 | `min-width: 56px`、高 `26px`、`padding: 0 8px`、`1px solid color-mix(in srgb, #1e1e24 22%, transparent)`、圆角 `5px`、`12px` / 800、无硬影；占位块底 `color-mix(in srgb, var(--assistant-marker, #1f7a6a) 30%, #f3efe2)`、描边透明、`pointer-events: none` |
| 字体 | 名称 20px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；说明与槽位用正文同字体 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |

## 样式
```css
.sop-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 32px;
  background: #f7f3e8;
  border: 2px dashed color-mix(in srgb, #1e1e24 32%, transparent);
  border-radius: 6px 10px;
  transform: rotate(-0.8deg);
}
.sop-card[data-tilt="1"] {
  transform: rotate(0.6deg);
}
.sop-card[data-tilt="2"] {
  transform: rotate(-0.3deg);
}
.sop-card:hover {
  border-color: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 55%, transparent);
  box-shadow: 3px 3px 0 0 color-mix(in srgb, var(--assistant-marker, #1f7a6a) 28%, transparent);
  transform: rotate(0deg) translate(-2px, -2px);
}
.sop-card__tape {
  position: absolute;
  top: -12px;
  left: 50%;
  width: 88px;
  height: 26px;
  border-radius: 2px;
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--assistant-marker, #1f7a6a) 42%, transparent) 0%,
    color-mix(in srgb, var(--assistant-marker, #1f7a6a) 14%, transparent) 100%
  );
  transform: translateX(-50%) rotate(-2deg);
}
.sop-card__name {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: #1e1e24;
  font-size: 20px;
  font-weight: 800;
  line-height: 1.25;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.sop-card__line {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: #6b6b74;
  font-size: 14px;
  line-height: 1.5;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.sop-card__trail {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
}
.sop-card__block {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  min-width: 56px;
  height: 26px;
  padding: 0 8px;
  border: 1px solid color-mix(in srgb, #1e1e24 22%, transparent);
  border-radius: 5px;
  color: #1e1e24;
  font-size: 12px;
  font-weight: 800;
  line-height: 1.25;
  border-color: transparent;
  background: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 30%, #f3efe2);
  pointer-events: none;
}
```

## 变体
- 倾斜三档：默认 `-0.8deg`；`[data-tilt="1"]` 为 `0.6deg`；`[data-tilt="2"]` 为 `-0.3deg`；相邻便签按序号轮转。
- 静息 / hover：静息只有 `2px` 虚线框、无影；hover 框色转身份色 `55%`、出 `3px 3px`（`28%`）浅影并抬 `-2px, -2px`。
- 占位块：底部第三块用 `.sop-card__block`，与动作同尺寸（`min-width: 56px` × `26px`）但无文字、`pointer-events: none`、`aria-hidden`。
- 动作数量：底部固定一排三块、宽度一致；动作少时用占位块补位，不拉宽单块。
- 换身份色：改 `--assistant-marker`（默认 `#1f7a6a`），胶带、hover 框色、浅影、占位块底一起换。
- 用法边界：名称 + 两行说明 + 一排等宽槽位；动作数量或宽度不固定、需要多段正文时不要用。

## 交互与可达性
- hover 才出影与位移，静止态不许挂 `2px` 墨框 + `2px` 黑影（会把便签读成"卡里放三个按钮"）。
- 卡片可点时键盘必须能到达：`outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 胶带是装饰：`pointer-events: none`，标记 `aria-hidden="true"`；胶带只用 `color-mix(..., transparent)` 做透明，不用 `backdrop-filter`；角度只许 `-2deg` 这一档，卡本体不倾斜时胶带也不许斜。
- `prefers-reduced-motion: reduce` 下取消位移与过渡，只保留框色与阴影变化。
- 按下（`:active`）时位移归零，不再抬起；占位块永不接收指针事件。
