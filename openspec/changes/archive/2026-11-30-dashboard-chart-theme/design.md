## 上下文

三个图表目前的结构是「`buildOption()` 里一个 60–170 行的字面量对象」。重复的是**主题**（字体、网格、轴线、tooltip/legend 底座、色板），不重复的是**数据形状**（x 轴类型、series 映射、formatter）。因此拆分点画在「主题 vs 数据」而不是「公共函数 vs 私有函数」。

## 决策

### 1. 放模块内，不放 shared

`useECharts`（机制）与 `chartFont`（唯一字体来源）是跨模块共享的；主题是「仪表盘这一刻的视觉」，其他模块的图表有自己的版式。放进 `shared/` 会让它成为无人负责的公共资产。目录选 `modules/dashboard/helpers/`，与已有 `hourlyPoints.ts` 同层。

### 2. 导出「工厂函数」而不是「常量对象」

ECharts 在 `setOption` 时会合并/持有传入对象，多个图共享同一个 `textStyle` 对象有被互相污染的风险；工厂函数每次返回新对象，调用方可以安全地展开覆盖。

### 3. 只提供四类构件

| 构件 | 形态 | 用在哪 |
|---|---|---|
| `chartTextStyle()` | `{ fontFamily, fontSize }` | 所有文本节点 |
| `chartBase()` | `animation + textStyle + grid` | 三个图的 option 起点 |
| `chartMotion()` | `animationEasing + animationDurationUpdate` | 今日图、柱状图（折线图没有这两项，保持原样） |
| `chartTooltip(extra)` / `chartLegend(extra)` / `chartAxisLine()` / `chartSplitLine()` / `chartAxisLabel(extra)` | 基础对象 + 展开覆盖 | 各图按需追加 formatter / type / itemGap |

不提供深合并函数（`mergeOption`）：三处调用点都是显式的，隐式深合并会让「哪个值来自主题、哪个来自组件」不可见。

### 4. 色值集中但仍然是字面量

canvas 里 `var(--…)` 不可用（ECharts 读的是 JS 值）。做法是把 5 个孤立色值与 2 个品牌色收进主题常量，并加一行注释说明「这些值必须与 `tokens.css` 的对应令牌保持一致」。不在本变更引入「从 CSS 读变量」的桥接层——那是另一个变更的收益/风险比问题。

## 风险与对策

| 风险 | 对策 |
|---|---|
| 视觉回归（改颜色/间距一字之差） | 逐字段对照：改动后 `buildOption()` 的返回值与改动前深比较，只允许键顺序不同 |
| 主题被后续随意扩成万能工具 | 文件头写明「只放三图共用的主题，单图特有的放组件」 |
| `chartFont` 引用点减少后，未来新图绕过主题 | 在 `helpers/` 新增文件的评审口径里写明：新图表先看能否用 `chartBase()` |

## 迁移顺序

1. 建 `chartTheme.ts`（纯新增，不改变任何渲染）。
2. 改 `TrendBarChart`（最小、91 行）→ typecheck。
3. 改 `ModelLineChart` → typecheck。
4. 改 `TodayUsageChart`（最复杂，含双轴与渐变）→ typecheck。
5. 全量：`typecheck` + `lint` + `test` + 风格门禁。

## 验证口径

- `npm run typecheck`：0 error
- `npm run lint`：0 error
- `npm test`（vitest）：既有用例全绿
- `npm run lint:styles` / `lint:lines`：通过
- 人工核对：三个组件 diff 中只应有「删字面量、换调用」，不应出现数值变化
