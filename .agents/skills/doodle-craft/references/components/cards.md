# 卡片组件

> **卡片字体**：全站默认已是手写体栈（`--font-body` = 拉丁 乐米小奶泡体 + 中文 乐米拾光手札体），卡片上的 `--app-font-card` 只是它的别名；卡片大数字仍走 `--app-font-card-number`（Cabin Sketch 优先）。字重靠全局 `font-synthesis: weight` 合成。字体族与场景见 [../tokens.md](../tokens.md) §1.5。

## 一、卡片类型

### 1. AppCard 钉板卡

**模块**：`.ac-card`（卡片）、`.ac-card__pin`（可选图钉）。

**样式**：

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
  border: 2px solid var(--ink, #1e1e24);
  border-radius: 50%;
  background: var(--card-accent, #f7c948);
  box-shadow: 1px 2px 0 0 rgba(30, 30, 36, 0.12);
  transform: translateX(-50%);
  pointer-events: none;
}
```

### 2. SketchCard 撕纸卡

**模块**：`.sketch-card`（卡片）、`.sketch-card__icon` / `__title` / `__desc` / `__pg`（计数）/ `__kill`（删除键）。

**样式**：

```css
.sketch-card {
  position: relative;
  box-sizing: border-box;
  min-height: 168px;
  padding: 16px 16px 28px;
  background: var(--card-bg, #f7f3e8);
  border: 1px solid var(--ink, #1e1e24);
  border-radius: 2px;
  box-shadow: 4px 4px 0 0 var(--card-accent, #f7c948);
  transform: rotate(var(--sketch-tilt, -1.2deg));
}
.sketch-card:hover,
.sketch-card:focus-visible {
  transform: rotate(0deg) translate(-1px, -1px);
  box-shadow: 5px 5px 0 0 var(--card-accent, #f7c948);
}
.sketch-card__icon {
  width: 34px;
  height: 34px;
  margin-bottom: 10px;
  display: grid;
  place-items: center;
  border: 2.5px solid var(--ink, #1e1e24);
  background: var(--card-accent, #f7c948);
}
.sketch-card__icon svg {
  width: 16px;
  height: 16px;
}
.sketch-card__title {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: -0.02em;
}
.sketch-card__desc {
  margin: 0;
  font-size: 14px;
  line-height: 1.4;
  opacity: 0.88;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}
.sketch-card__pg {
  position: absolute;
  right: 12px;
  bottom: 10px;
  font-size: 12px;
  font-weight: 700;
  opacity: 0.45;
}
.sketch-card__kill {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 26px;
  height: 22px;
  display: grid;
  place-items: center;
  padding: 0;
  border: 1px solid var(--ink, #1e1e24);
  background: transparent;
  font-size: 12px;
  font-weight: 800;
  opacity: 0.45;
  cursor: pointer;
}
.sketch-card__kill:hover {
  background: var(--danger, #f56b6a);
  color: #fff;
  opacity: 1;
}
```

### 3. KpiCard 指标卡

**模块**：`.kpi-card` 基座；`kpi` 形体 = `.kpi-card__shape` + `__label` + `__value`；`entry` 形体 = `__pin` + `__head`（`__icon` / `__title`）+ `__stat`（`__value` / `__desc`）。

**样式**：

```css
.kpi-card {
  --accent: var(--kpi-accent, #f7c948);
  position: relative;
  box-sizing: border-box;
  background: var(--card-bg, #f7f3e8);
  border: 2.5px solid color-mix(in srgb, var(--accent) 42%, var(--paper, #f3efe2));
  border-radius: 2px;
  box-shadow:
    4px 4px 0 0 color-mix(in srgb, var(--accent) 42%, var(--paper, #f3efe2)),
    8px 8px 0 0 color-mix(in srgb, var(--accent) 20%, var(--paper, #f3efe2)),
    12px 12px 0 0 color-mix(in srgb, var(--accent) 8%, var(--paper, #f3efe2));
  transform: rotate(var(--kpi-tilt, -0.8deg));
}
.kpi-card--kpi {
  min-width: 120px;
  padding: 16px 24px 8px;
  text-align: center;
}
.kpi-card__shape {
  width: 22px;
  height: 22px;
  margin: 0 auto 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  border: 2px solid var(--kpi-shape-border, #f7f3e8);
}
.kpi-card__shape--square {
  border-radius: 2px;
}
.kpi-card__shape--diamond {
  transform: rotate(45deg);
}
.kpi-card__shape--circle {
  border-radius: 50%;
}
.kpi-card__shape--triangle {
  width: 24px;
  height: 20px;
  border: 0;
  clip-path: polygon(50% 0%, 0% 100%, 100% 100%);
}
.kpi-card__shape-inner {
  width: 6px;
  height: 6px;
  background: var(--card-bg, #f7f3e8);
  border-radius: 1px;
}
.kpi-card__shape--triangle .kpi-card__shape-inner {
  width: 5px;
  height: 5px;
  margin-top: 4px;
}
.kpi-card__shape--circle .kpi-card__shape-inner {
  display: none;
}
.kpi-card__label {
  margin-bottom: 2px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.04em;
}
.kpi-card__value {
  font-size: 32px;
  font-weight: 800;
  line-height: 1.1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--accent) 48%, var(--ink, #1e1e24)) 0%,
    color-mix(in srgb, var(--accent) 30%, var(--ink, #1e1e24)) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--accent) 30%, var(--ink, #1e1e24));
  -webkit-text-fill-color: transparent;
}
.kpi-card--entry {
  display: flex;
  flex-direction: column;
  width: 100%;
  min-height: 142px;
  padding: 14px 12px 10px;
}
.kpi-card__pin {
  position: absolute;
  top: -7px;
  left: 50%;
  width: 12px;
  height: 12px;
  border: 2px solid var(--ink, #1e1e24);
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 1px 2px 0 0 rgba(30, 30, 36, 0.12);
  transform: translateX(-50%);
}
.kpi-card__head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  min-width: 0;
}
.kpi-card__icon {
  width: 26px;
  height: 26px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: 2px solid var(--ink, #1e1e24);
  border-radius: 2px;
  background: var(--accent);
  box-shadow: 2px 2px 0 0 rgba(30, 30, 36, 0.1);
}
.kpi-card__icon svg {
  width: 14px;
  height: 14px;
}
.kpi-card__title {
  flex: 1;
  min-width: 0;
  font-size: 16px;
  font-weight: 800;
  line-height: 1.25;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.kpi-card__stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 0 4px;
  text-align: center;
}
.kpi-card--entry .kpi-card__value {
  display: block;
  letter-spacing: -0.03em;
  line-height: 1;
}
.kpi-card__desc {
  font-size: 14px;
  font-weight: 600;
  line-height: 1.4;
  color: var(--text-muted, #6f6b78);
}
```

### 4. 错误内容卡

**模块**：`.bug-detail__body`。

**样式**：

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


## 二、卡片场景

> 只给**类型**与**关键样式**，不写用法。

### 1. 便签卡片01

**类型**：KpiCard（`variant="kpi"`）。

**关键样式**：

```css
.kpi-card {
  position: relative;
  min-width: 120px;
  background: var(--color-white);
  border: 2.5px solid color-mix(in srgb, var(--kpi-accent) 42%, var(--paper));
  border-radius: 2px;
  box-shadow:
    4px 4px 0 0 color-mix(in srgb, var(--kpi-accent) 42%, var(--paper)),
    8px 8px 0 0 color-mix(in srgb, var(--kpi-accent) 20%, var(--paper)),
    12px 12px 0 0 color-mix(in srgb, var(--kpi-accent) 8%, var(--paper));
  transform: rotate(-0.8deg);
}
.kpi-card--kpi {
  text-align: center;
  padding: 16px 24px 8px;
}
.kpi-card__shape {
  width: 22px;
  height: 22px;
  margin: 0 auto 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--kpi-accent);
  border: 2px solid var(--kpi-shape-border, #f7f3e8);
}
.kpi-card__shape--square {
  border-radius: 2px;
}
.kpi-card__shape-inner {
  width: 6px;
  height: 6px;
  background: var(--color-white);
  border-radius: 1px;
}
.kpi-card__label {
  margin-bottom: 2px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--app-text-primary);
}
.kpi-card__value {
  font-size: 32px;
  font-weight: 800;
  line-height: 1.1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--kpi-accent) 48%, var(--ink)) 0%,
    color-mix(in srgb, var(--kpi-accent) 30%, var(--ink)) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--kpi-accent) 30%, var(--ink));
  -webkit-text-fill-color: transparent;
}
```

### 2. 日历卡片02

**类型**：KpiCard（`variant="entry"`，`StatsCard` 包装）。

**关键样式**（外壳同 01，颜色换 `--kpi-accent`）：

```css
.kpi-card--entry {
  display: flex;
  flex-direction: column;
  min-height: 142px;
  padding: 14px 12px 10px;
}
.kpi-card__pin {
  position: absolute;
  top: -7px;
  left: 50%;
  width: 12px;
  height: 12px;
  border: 2px solid var(--ink);
  border-radius: 50%;
  background: var(--kpi-accent);
  box-shadow: 1px 2px 0 0 var(--kpi-pin-shadow, rgba(30, 30, 36, 0.12));
  transform: translateX(-50%);
}
.kpi-card__head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.kpi-card__icon {
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--kpi-accent);
  box-shadow: 2px 2px 0 0 var(--kpi-icon-shadow, rgba(30, 30, 36, 0.1));
}
.kpi-card__icon svg {
  width: 14px;
  height: 14px;
  stroke: var(--ink);
}
.kpi-card__title {
  flex: 1;
  font-size: 16px;
  font-weight: 800;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.kpi-card__stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  text-align: center;
  padding: 0 4px;
}
.kpi-card--entry .kpi-card__value {
  display: block;
  letter-spacing: -0.03em;
  line-height: 1;
}
.kpi-card__desc {
  font-size: 14px;
  font-weight: 600;
  color: var(--app-text-secondary);
  line-height: 1.4;
}
```

### 3. 表单卡片03

**类型**：AppCard + `.part-card` 皮肤。

**关键样式**（颜色换 `--part-accent`）：

```css
.part-card {
  position: relative;
  height: 100%;
  border: 2px solid color-mix(in srgb, var(--part-accent) 42%, var(--paper));
  border-radius: 2px;
  background: color-mix(in srgb, var(--ink) 4%, var(--paper));
  box-shadow:
    4px 4px 0 0 color-mix(in srgb, var(--part-accent) 42%, var(--paper)),
    8px 8px 0 0 color-mix(in srgb, var(--part-accent) 20%, var(--paper)),
    12px 12px 0 0 color-mix(in srgb, var(--part-accent) 8%, var(--paper));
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
  border: 2px solid var(--ink);
  border-radius: 50%;
  background: var(--part-accent);
  transform: translateX(-50%);
}
.part-card::after {
  content: "";
  position: absolute;
  top: 0;
  right: 0;
  width: 40px;
  height: 40px;
  background: color-mix(in srgb, var(--part-accent) 28%, var(--paper));
  border-left: 2px solid color-mix(in srgb, var(--part-accent) 28%, var(--paper));
  border-bottom: 2px solid color-mix(in srgb, var(--part-accent) 28%, var(--paper));
  border-bottom-left-radius: 100%;
}
.part-card__head {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 12px 16px;
  border-bottom: 1px solid color-mix(in srgb, var(--ink) 12%, transparent);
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
  color: var(--app-text-secondary);
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.08em;
  cursor: pointer;
}
.part-no {
  flex: 0 0 auto;
  width: 20px;
  height: 20px;
  color: var(--part-accent);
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
  border-bottom: 1px solid color-mix(in srgb, var(--ink) 12%, transparent);
}
.part-card__hero-label {
  color: var(--app-text-secondary);
  font-size: 14px;
  font-weight: 600;
}
.part-card__hero-value {
  font-size: 24px;
  font-weight: 800;
  line-height: 1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--part-accent) 48%, var(--ink)) 0%,
    color-mix(in srgb, var(--part-accent) 30%, var(--ink)) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--part-accent) 30%, var(--ink));
  -webkit-text-fill-color: transparent;
}
.part-card__row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  flex: 1;
}
.part-card__row + .part-card__row {
  border-top: 1px solid color-mix(in srgb, var(--ink) 8%, transparent);
}
.part-card__cell {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
  padding: 8px 16px;
}
.part-card__cell + .part-card__cell {
  border-left: 1px solid color-mix(in srgb, var(--ink) 8%, transparent);
}
.part-card__cell span {
  color: var(--app-text-secondary);
  font-size: 14px;
  font-weight: 600;
}
.part-card__cell b {
  font-size: 16px;
  font-weight: 800;
  line-height: 1.1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--part-accent) 48%, var(--ink)) 0%,
    color-mix(in srgb, var(--part-accent) 30%, var(--ink)) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--part-accent) 30%, var(--ink));
  -webkit-text-fill-color: transparent;
}
.part-card em {
  margin-left: 2px;
  color: var(--app-text-primary);
  -webkit-text-fill-color: var(--app-text-primary);
  background-image: none;
  font-size: 14px;
  font-style: normal;
  font-weight: 600;
}
```

### 4. 目录卡片04

**类型**：SketchCard。

**关键样式**（颜色换 `--sketch-accent`）：

```css
.sketch-card {
  position: relative;
  min-height: 168px;
  padding: 16px 16px 28px;
  background: var(--color-white);
  border: 1px solid var(--ink);
  border-radius: 2px;
  box-shadow: 4px 4px 0 0 var(--sketch-accent, #f7c948);
  transform: rotate(var(--sketch-tilt, -1.2deg));
}
.sketch-card__icon {
  width: 34px;
  height: 34px;
  margin-bottom: 10px;
  display: grid;
  place-items: center;
  border: 2.5px solid var(--ink);
  background: var(--sketch-accent);
}
.sketch-card__title {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: -0.02em;
  color: var(--app-text-primary);
}
.sketch-card__desc {
  font-size: 14px;
  line-height: 1.4;
  color: var(--app-text-primary);
  opacity: 0.88;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}
.sketch-card__pg {
  position: absolute;
  right: 12px;
  bottom: 10px;
  font-size: 12px;
  font-weight: 700;
  opacity: 0.45;
  color: var(--app-text-primary);
}
.sketch-card__kill {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 26px;
  height: 22px;
  display: grid;
  place-items: center;
  border: 1px solid var(--ink);
  background: transparent;
  color: var(--app-text-primary);
  font-size: 12px;
  font-weight: 800;
  opacity: 0.45;
  cursor: pointer;
}
.sketch-card:hover,
.sketch-card:focus-visible {
  transform: rotate(0deg) translate(-1px, -1px);
  box-shadow: 5px 5px 0 0 var(--sketch-accent);
}
.sketch-card__kill:hover {
  background: var(--app-marker-red);
  color: #fff;
  opacity: 1;
}
```

### 5. 助手卡片05

**类型**：AssistantCard（`.assistant-card`，独立组件）。


**关键样式**：

```css
.assistant-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px 16px 16px;
  background: var(--paper, #f3efe2);
  border: 2.5px dashed var(--ink, #1e1e24);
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
  box-shadow: 0 0 0 3px var(--paper, #f3efe2);
  transform: translateX(-50%);
}
.assistant-card__avatar,
.assistant-card__swatch {
  width: 88px;
  height: 88px;
  border: 2.5px solid var(--ink);
  border-radius: 50%;
}
.assistant-card__avatar {
  object-fit: cover;
}
.assistant-card__swatch {
  background: linear-gradient(
    165deg,
    var(--assistant-marker) 0%,
    color-mix(in srgb, var(--assistant-marker) 34%, var(--paper)) 100%
  );
}
.assistant-card__name {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--ink);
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
  color: var(--app-text-secondary);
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
.assistant-card__action {
  min-height: 30px;
  padding: 0 8px;
  border: 1.5px dashed var(--ink);
  border-radius: 2px;
  background: transparent;
  color: var(--ink);
  font-size: 12px;
  font-weight: 800;
  cursor: pointer;
}
.assistant-card__action:hover {
  transform: translate(-1px, -1px);
  box-shadow: 2px 2px 0 0 var(--assistant-marker);
}
.assistant-card__action--config {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--c-workflow) 20%, var(--paper)),
    color-mix(in srgb, var(--c-workflow) 5%, var(--paper))
  );
}
.assistant-card__action--chat {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--c-device) 20%, var(--paper)),
    color-mix(in srgb, var(--c-device) 5%, var(--paper))
  );
}
.assistant-card__action--publish {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--c-case) 20%, var(--paper)),
    color-mix(in srgb, var(--c-case) 5%, var(--paper))
  );
}
```

### 6. 工作流卡片06

**类型**：AssistantCard（`.sop-card` 形体，独立组件）。


**关键样式**：

```css
.sop-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 32px;
  background: var(--app-bg-card, #f7f3e8);
  border: 2px dashed color-mix(in srgb, var(--ink, #1e1e24) 32%, transparent);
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
  color: var(--ink);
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
  color: var(--app-text-secondary);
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
.sop-card__action,
.sop-card__block {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  min-width: 56px;
  height: 26px;
  padding: 0 8px;
  border: 1px solid color-mix(in srgb, var(--ink) 22%, transparent);
  border-radius: 5px;
  color: var(--ink);
  font-size: 12px;
  font-weight: 800;
  line-height: 1.25;
}
.sop-card__action {
  background: var(--paper);
  cursor: pointer;
}
.sop-card__action--config {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--c-workflow) 20%, var(--paper)),
    color-mix(in srgb, var(--c-workflow) 5%, var(--paper))
  );
}
.sop-card__action--task {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--c-element) 20%, var(--paper)),
    color-mix(in srgb, var(--c-element) 5%, var(--paper))
  );
}
.sop-card__action:hover {
  transform: translate(-1px, -1px);
  box-shadow: 2px 2px 0 0 color-mix(in srgb, var(--ink) 20%, transparent);
}
.sop-card__block {
  border-color: transparent;
  background: color-mix(in srgb, var(--assistant-marker) 30%, var(--paper));
  pointer-events: none;
}
```

### 7. 日志卡片07

**类型**：ThreadLogPanel（`.thread-log__card`）。


**关键样式**：

```css
.thread-log__card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 4px;
  width: 100%;
  padding: 16px;
  border: 1.5px dashed color-mix(in srgb, var(--assistant-marker, #1f7a6a) 70%, var(--paper, #f3efe2));
  border-radius: 6px 10px;
  background: var(--app-bg-card, #f7f3e8);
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
  background: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 26%, var(--paper, #f3efe2));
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
  color: var(--app-text-secondary);
  font-size: 12px;
}
.thread-log__summary {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
```

### 8. 命中卡片08

**类型**：HitCard（`.ks-hit`）。


**关键样式**：

```css
.ks-hit {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  border: 1px solid color-mix(in srgb, var(--ink, #1e1e24) 10%, transparent);
  border-radius: 6px 10px;
  background: var(--app-bg-card, #f7f3e8);
}
```

### 9. 登录卡片09

**类型**：LoginCard / RegisterCard，外层 `.meeting-doodle`。


**关键样式**：

```css
.meeting-doodle {
  position: relative;
  width: 100%;
  max-width: 420px;
  padding: 24px;
  border: 2.5px solid var(--ink, #1e1e24);
  background: var(--app-bg-card, #f7f3e8);
  box-shadow: 4px 4px 0 0 var(--c-case, #4ecdc4);
  transform: rotate(1.2deg);
}
.meeting-doodle__tape {
  position: absolute;
  top: -8px;
  left: 50%;
  width: 72px;
  height: 16px;
  background: var(--c-dashboard, #f7c948);
  transform: translateX(-50%) rotate(-2deg);
}
```

