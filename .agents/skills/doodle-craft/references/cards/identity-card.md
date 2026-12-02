# 颜料片卡 `.assistant-card`

一句话：一张卡代表一个"主体"（人或角色）；靠顶边身份色图钉 + `88×88` 头像或色圆 + 名称 + 副行识别，`2.5px` 虚线外框 + 单阶身份色硬影。

## 结构
- `.assistant-card`：卡片本体，`padding: 24px 16px 16px`，纵向 flex、居中、`gap: 8px`
- `.assistant-card__pin`：顶边身份色图钉，`12×12`，`top: -6px`
- `.assistant-card__avatar` 或 `.assistant-card__swatch`：`88×88` 圆，二选一（头像 / 身份色圆）
- `.assistant-card__name`：名称，16px 单行省略
- `.assistant-card__role`：副行，14px 单行省略
- `.assistant-card__actions`：底部动作区，横向 wrap、居中、`gap: 8px`、`margin-top: 4px`

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `2.5px dashed #1e1e24`；卡底 `#f3efe2` |
| 圆角 / 硬影 | 圆角 `2px`；硬影 `4px 4px 0 0 var(--assistant-marker, #1f7a6a)`，hover 加到 `6px 6px` |
| 内距 / 最小高 | `padding: 24px 16px 16px`；`gap: 8px`；不设最小高 |
| 倾斜 | 默认 `-0.8deg`；`[data-tilt="1"]` 为 `0.6deg`；`[data-tilt="2"]` 为 `-0.3deg`；hover 回 `0deg` 并 `translate(-2px, -2px)` |
| 图钉 | `12×12`，`top: -6px`、`left: 50%`、`translateX(-50%)`；圆角 `50%`，底色 `var(--assistant-marker, #1f7a6a)`，纸色光晕 `0 0 0 3px #f3efe2`（把虚线断开，读作"钉在板上"） |
| 头像 / 色圆 | `88×88`，`2.5px solid #1e1e24`，圆角 `50%`；头像 `object-fit: cover`；色圆 `165deg` 渐变，身份色 `0%` → 身份色 `34%` 与纸色 `#f3efe2` 混到 `100%` |
| 名称 / 副行 | 名称 `16px` / 800、行高 `1.25`、色 `#1e1e24`；副行 `14px`、行高 `1.4`、色 `#6b6b74`；两者都 `max-width: 100%` + 单行省略 |
| 动作区 | `display: flex`、`flex-wrap: wrap`、`justify-content: center`、`gap: 8px`、`margin-top: 4px` |
| 字体 | 名称 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；副行与其他控件同字体 |

## 样式
```css
.assistant-card {
  --assistant-marker-soft: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 34%, #f3efe2);
  --assistant-marker-tint: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 10%, #f3efe2);
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px 16px 16px;
  background: #f3efe2;
  border: 2.5px dashed #1e1e24;
  border-radius: 2px;
  box-shadow: 4px 4px 0 0 var(--assistant-marker, #1f7a6a);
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
.assistant-card__pin {
  position: absolute;
  top: -6px;
  left: 50%;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--assistant-marker, #1f7a6a);
  box-shadow: 0 0 0 3px #f3efe2;
  transform: translateX(-50%);
}
.assistant-card__avatar,
.assistant-card__swatch {
  width: 88px;
  height: 88px;
  border: 2.5px solid #1e1e24;
  border-radius: 50%;
}
.assistant-card__avatar {
  object-fit: cover;
}
.assistant-card__swatch {
  background: linear-gradient(
    165deg,
    var(--assistant-marker, #1f7a6a) 0%,
    color-mix(in srgb, var(--assistant-marker, #1f7a6a) 34%, #f3efe2) 100%
  );
}
.assistant-card__name {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 800;
  line-height: 1.25;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.assistant-card__role {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: #6b6b74;
  font-size: 14px;
  line-height: 1.4;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.assistant-card__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  margin-top: 4px;
}
```

## 变体
- 倾斜三档：默认 `-0.8deg`；`[data-tilt="1"]` 为 `0.6deg`；`[data-tilt="2"]` 为 `-0.3deg`；相邻卡片按序号轮转，不要全部 `0deg`。
- 圆二选一：有图用 `.assistant-card__avatar`（`object-fit: cover`），没图用 `.assistant-card__swatch`（身份色 `165deg` 渐变）。

身份色五支（`--assistant-marker`，默认 `#1f7a6a`）：

| 名称 | 色值 | 观感 |
| --- | --- | --- |
| `teal` | `#1f7a6a` | 深青绿（默认 / 回落值） |
| `ink` | `#2c3a4a` | 墨蓝灰 |
| `amber` | `#b2710c` | 赭橙 |
| `rose` | `#b44a6a` | 玫红 |
| `moss` | `#3d6b32` | 苔绿 |

- 一卡一色：身份色只用于图钉、硬影、中间圆、动作浅底、胶带这几处，**不铺卡底、不铺页面底**；卡底始终是 `#f3efe2`。
- 同色深浅渐变只允许用在"无头像的中间圆"与身份动作上，卡底、弹窗底、页面底仍是纸色 / 白卡。
- 相邻卡片取不同色：按上一张的色轮转，不按彩虹序排。
- 用法边界：身份卡，信息上限就是四层；数据卡与三行以上字段不要用。

身份色派生值写在卡片自己的规则里现算——`--assistant-marker-soft` 是渐变浅端（身份色 `34%` + 纸色 `#f3efe2`），`--assistant-marker-tint` 是浅底 hover（身份色 `10%` + 纸色 `#f3efe2`），不落页面级。

写在祖先页面上会踩坑：自定义属性的 `var()` 在**声明它的元素**上求值，页面级声明会被算成回落笔色再往下继承，表现为「所有卡片共用一档浅色」。

## 交互与可达性
- hover：回正到 `0deg`、`translate(-2px, -2px)`、硬影从 `4px 4px` 加到 `6px 6px`；没有过渡，瞬时切换。
- 卡片可点时键盘必须能到达：`outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 图钉是装饰：`pointer-events: none`，标记 `aria-hidden="true"`，不响应点击。
- 名称与副行都是单行省略，超长时截断，不折行、不换行。
- `prefers-reduced-motion: reduce` 下取消位移与过渡，只保留硬影变化。
- 按下（`:active`）时位移归零，不再抬起；没有 `:disabled` 态；动作区只是布局容器，不参与 hover 判定。
