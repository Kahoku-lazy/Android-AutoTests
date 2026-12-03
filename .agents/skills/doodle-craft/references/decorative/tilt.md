# 微倾

一句话：给并排的卡片加上 ±0.4°~1.5° 的极轻旋转，让一面网格读成"手贴上去的一排纸片"；只用在成组出现的卡片上，单张卡不硬套。

## 结构与几何

| 维度 | 取值 |
| --- | --- |
| 角度池 | `SKETCH_TILTS` = `-1.5 / 1 / -0.6 / 1.2 / -1 / 0.8 / 0.4 / -0.9`（单位 deg，八值循环，量级 ±0.4°~1.5°） |
| 首选注入 | 共享卡按 `v-for` 下标取 `sketchTiltAt(i)`（即池内第 `i % 8` 个值），同批注入 `sketchToneAt(i)` 给 accent 轮转 |
| 自建网格写法 | 三值轮转 `-0.8° / 0.6° / -0.3°`，按 `nth-child(3n+1 / 3n+2 / 3n+3)` 落 |
| 自定义属性 | `rotate(var(--sketch-tilt, -1.2deg))`（撕纸卡）、`rotate(var(--kpi-tilt, -0.8deg))`（指标卡）；属性值由父级按序号写，类里只留回落值 |
| 单值变体 | 撕纸卡 `-1.2°`；大框表单卡 `1.2°`（与撕纸卡反向，读作"贴在对面"）；颜料片卡 / 胶带便签卡走三值 `-0.8° / 0.6° / -0.3°` |
| hover | 回正 `rotate(0deg)` + 抬起 `translate(-1px, -1px)` ~ `translate(-2px, -2px)`，阴影同时加一档 |
| active | 位移归零 |
| 减动效 | `prefers-reduced-motion: reduce` 下取消 hover 位移与过渡 |
| 禁止 | 网格全部 `0deg`；就地写行内 `transform` |

## 样式

```css
/* 自建网格：三值轮转 */
.cards > :nth-child(3n+1) {
  transform: rotate(-0.8deg);
}
.cards > :nth-child(3n+2) {
  transform: rotate(0.6deg);
}
.cards > :nth-child(3n+3) {
  transform: rotate(-0.3deg);
}
.cards > :hover {
  transform: rotate(0deg) scale(1.03);
  z-index: 5;
}

/* 共享卡：值由父级按序号注入 */
.sketch-card {
  transform: rotate(var(--sketch-tilt, -1.2deg));
}
.sketch-card:hover,
.sketch-card:focus-visible {
  transform: rotate(0deg) translate(-1px, -1px);
  box-shadow: 5px 5px 0 0 var(--card-accent, #f7c948);
}
.kpi-card {
  transform: rotate(var(--kpi-tilt, -0.8deg));
}
.assistant-card {
  transform: rotate(-0.8deg);
}
.assistant-card[data-tilt="1"] {
  transform: rotate(0.6deg);
}
.assistant-card[data-tilt="2"] {
  transform: rotate(-0.3deg);
}
.assistant-card:hover {
  transform: rotate(0deg) translate(-2px, -2px);
  box-shadow: 6px 6px 0 0 var(--assistant-marker, #1f7a6a);
}

/* 反向单值：大框表单卡 */
.meeting-doodle {
  transform: rotate(1.2deg);
}

@media (prefers-reduced-motion: reduce) {
  .cards > :hover,
  .sketch-card:hover,
  .sketch-card:focus-visible,
  .assistant-card:hover {
    transform: none;
  }
}
```

## 规则

- 优先共享卡：父级按 `v-for` 下标注入 `sketchTiltAt(i)` / `sketchToneAt(i)`，八值池 `SKETCH_TILTS` 轮转，hover 回正与位移由共享卡自己负责；只有自建网格才退回三值。
- 三值与八值都只承载"轮转"：同一面网格只用其中一套，不要一半卡片取池值、一半取 `nth-child` 值。
- 三值档位是 `-0.8° / 0.6° / -0.3°`；同量级的邻近取样（如 `-0.5 / 0.4 / -0.3deg`）属同档容差，量级落在 ±0.3°~0.8° 内即算合规，但**一次只用一组**。
- **禁止**网格里卡片全部 `0deg` 排排坐：整片回正等于把手工感抹掉。
- **禁止**就地写行内 `transform`：行内样式的优先级高于类选择器，会压掉 hover 回正，卡片永远停在自己那个角度。微倾只能走上面两种机制之一。
- 角度上限 `±1.5°`；`1.2°` 这档只留给大框表单卡（与撕纸卡 `-1.2°` 反向成对），其它卡不借用。
- hover 一律回正 + 抬起 `1–2px`，阴影加一档；`:active` 位移归零；焦点态走 `outline: 2px solid #f7c948; outline-offset: 2px`，不靠旋转表达焦点。
- `prefers-reduced-motion: reduce` 下只取消 hover 位移与过渡；**不要**把 `transform: none` 写到卡片本体，否则整片微倾消失。
- 倾斜的是卡，不是卡里的内容：卡片内的文字、表格、输入框不跟着 rotate。
- 胶带的角度与卡的角度各自写在自己的元素上，见 [图钉与胶带](pin-tape.md)：卡不倾斜时胶带也不许斜。
