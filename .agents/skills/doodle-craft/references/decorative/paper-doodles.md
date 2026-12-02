# 纸面涂鸦

一句话：在暖白纸面 `#f3efe2` 上撒 13 笔稀疏的螺旋、双环、波浪、箭头与星形，让整页读成"一张被手画过的纸"；只在主内容区做背景气氛，不承载任何信息，也不参与交互。

## 结构与几何

| 维度 | 取值 |
| --- | --- |
| 纸面底色 | `#f3efe2` 暖白实色，页面底就是它，不用纯白 |
| 挂载点 | 应用根的主内容容器 `main.main-content` 内，由 `.main-content` 提供定位上下文 |
| 铺满方式 | `position: absolute; inset: 0`，根 `overflow: hidden` 裁掉出血 |
| 层级 | `z-index: 0`；滚动容器 `.main-content__body` 盖在涂鸦之上 |
| 可点性 | `pointer-events: none`，根带 `aria-hidden="true"` |
| 图形数量 | 13 件内联 SVG |
| 图形种类 | 螺旋 / 双环 / 波浪 / 箭头 / 星形 |
| 单件尺寸 | 各 SVG 自带 `width` / `height`，一件一尺寸；不统一缩放、不改 `viewBox` 比例 |
| 单件落位 | `position: absolute` + 逐件写 `top` / `left`（或 `right` / `bottom`），13 件各自固定，不靠随机数或脚本计算 |
| 描边 | 四支涂鸦笔：棕 `#794f29`、红 `#f56b6a`、青绿 `#4ecdc4`、黄 `#ffd93d` |
| 不透明度 | 逐件手写在 `0.07–0.7`，不在父级统一乘一次 |
| 疏密 | 稀疏：13 件铺开整页、互不重叠，不给每个区块都补一件 |
| 侧栏 | 不挂；无侧栏的独立页也不挂 |

## 样式

```css
.main-content {
  position: relative;
}
.main-content__body {
  position: relative;
  z-index: 1;
}
.paper-doodles {
  position: absolute;
  inset: 0;
  overflow: hidden;
  z-index: 0;
  pointer-events: none;
}
.paper-doodles__item {
  position: absolute;
}
```

## 规则

- 纸面必须暖白实色 `#f3efe2`：**禁止**点阵纸纹（dot grid）、横线本（ruled lines）、网格纹理充当装饰，那会把涂鸦风读成"打印纸"。
- 涂鸦只挂主内容区，**不进侧栏**；没有侧栏的独立页不挂，避免涂鸦压到侧栏导航上。
- 一律 `pointer-events: none` + `aria-hidden="true"`：涂鸦不是内容，不接点击、不进 tab 序、不被读屏念出。
- `z-index: 0` 是硬档位：涂鸦永远在内容之下，正文层保持 `z-index: 1` 盖住它；不要为了"看得更清楚"把涂鸦抬上去。
- 只描边、不填充；四支笔取值固定（棕 `#794f29` / 红 `#f56b6a` / 青绿 `#4ecdc4` / 黄 `#ffd93d`），不引入第五种颜色。
- 稀疏是硬指标：13 件铺满一页即可，不叠字、不压表、不在每个卡片旁复制一枚。
- 单件透明度逐个手写，落在 `0.07–0.7`；不要用 `opacity` 之外的手法（滤镜、混合模式）统一调淡。
- 涂鸦本身不倾斜、不做 hover：微倾只给卡片，见 [微倾](tilt.md)。
- 分区外壳与卡片网格分别见 [分区](../layout/section.md) 与 [卡片目录](../cards/)，纸面涂鸦不替代它们。
