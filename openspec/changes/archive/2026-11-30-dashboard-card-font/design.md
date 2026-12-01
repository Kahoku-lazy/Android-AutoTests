## 上下文

字体在仪表盘里有三个来源：卡内 `--app-font-card`、图表 canvas 的 `CARD_FONT_FAMILY`（同一个字体栈）、页面骨架 `--app-font-display`（解析到 `--font-body` = HarmonyOS）。前两者一致，第三个是唯一的例外。

## 决策

### 1. 挂在页面根节点，而不是逐个选择器改

`.dashboard-workbench` 是 index.vue 的根 class，整张样式表都已经用它做前缀。在根上设 `font-family` 一次，页面里所有没有显式声明字体的文字都会跟随，比逐个 `.chapter-title` / `.subhead` / `.part-card__meta` 去补更稳，也不会漏掉后续新增的元素。

### 2. 同时覆盖 `--el-font-family`

Element Plus 组件内的文字读的是 `--el-font-family`（在 `tokens.css` 里指向 `--app-font`），只设 `font-family` 盖不住它。在页面根上把 `--el-font-family` 一起改掉，才能做到「页内 EP 文字也跟随、页外不变」。

### 3. 显式声明 display 的两处改成 card-title

继承优先级低于显式声明，所以 `.chapter-title` 与 `.timeline__title` 必须改。选 `--app-font-card-title` 而不是 `--app-font-card`：语义上它们是标题，且两个令牌当前字体栈相同，改成 card-title 不会引入差异，后续若标题字体分化也能自动跟上。

### 4. 页标题走品牌字体，保持不动

`WorkbenchHeader` 的 `.brand-title` 显式写 `--app-font-brand`，继承会被它覆盖，因此根节点改动天然不影响它。反过来也不需要额外写覆盖规则。

### 5. KPI 数字不动

`--app-font-card-number` 以 `TaskPilotLatin`（Cabin Sketch）打头，是「卡片数字」这一档，属于手绘字体族的另一支。本次口径是「页面骨架从系统字体换到手绘字体」，不是「把所有字体统一成一个」，因此不动数字档。

## 风险与对策

| 风险 | 对策 |
|---|---|
| 手绘字体字宽不同，标题换行位置变化 | 页面标题类字号本就不大（14–20px），改动后跑一次风格门禁 + 人工看一眼仪表盘 |
| `--el-font-family` 覆盖溢出到全局 | 只写在 `.dashboard-workbench` 作用域内，自定义属性随作用域继承，页外不受影响 |
| 后续有人在页面里写死 `font-family` 又破坏口径 | 本次不新增机制；如需守护，另立「样式门禁加一条：仪表盘内不得出现 `--app-font-display`」 |

## 验证口径

- `npm run lint:styles`（含字号刻度、令牌来源检查）通过
- `npm run typecheck`、`npm run lint`、`npm test` 通过
- 人工核对：仪表盘页（需本地服务）标题「仪表盘」仍是品牌字体，其余中文为手札体
