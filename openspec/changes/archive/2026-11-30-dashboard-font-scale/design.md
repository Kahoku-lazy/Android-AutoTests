## 上下文

仪表盘有 4 个文件、41 条 `font-size` 声明，此前分别取 `--app-size-xs/sm/md/lg/xl`，没有统一角色映射。需求方给了三档口径，落地方式有两种：逐条写具体令牌，或先定义三个档位变量再引用。

## 决策

### 1. 用档位变量，不逐条写具体字号

```css
.dashboard-workbench {
  --dash-title: var(--app-size-xl);
  --dash-text: var(--app-size-lg);
  --dash-meta: var(--app-size-md);
}
```

好处：今后调整某档（比如把正文收到 18）只改一处；且「这条是标题还是正文」在代码里是显式语义，不用回头猜。

### 2. 档位与角色的映射

| 档位 | 令牌 | 落到的角色 |
|---|---|---|
| `--dash-title` (24) | `--app-size-xl` | `.chapter-title`（平台概览 / AI 用量 / 趋势与动态）、`.subhead`、`.part-card__title`、`.trends-tasks-card__title`、`.timeline__title` |
| `--dash-text` (20) | `--app-size-lg` | 列表正文、描述、卡片值、空态、动作按钮、`.task-row__title`、`.summary-chip__value` |
| `--dash-meta` (16) | `--app-size-md` | `.timeline-item__time`、`.task-row__time`、`.dashboard__footer`、`.chapter-eyebrow`、`.subhead__tag`、`.chip`、`.part-card__stamp`、`.summary-chip`、`.case-icon` |

### 3. 不改的三类

| 对象 | 字号 | 原因 |
|---|---|---|
| `.stats-card__stat strong` | 42 | 数字档，刻度外单列 |
| `.part-card__hero-value` | 24 | 数字档（`--app-font-card-number`） |
| `.part-no__text` | 12 | 24×24 SVG 画布内，放到 16 会溢出 |
| `KpiCard.vue` 等共享件 | — | 跨模块共用，改字号会连坐其它页面 |

### 4. 图表不用改

`chartTheme` 的 `CARD_FONT_SIZE = 16` 正好等于「时间与注释」档；坐标轴、图例本来就是注释语义，天然对齐。

## 风险与对策

| 风险 | 对策 |
|---|---|
| 正文字号 +6px，卡片内换行增多、行高不够 | 本轮只调字号；实测后若挤压，按区块上调 `line-height` 或最小高度 |
| 41 条规则批量替换可能错位 | 用「选择器 → 档位」映射表批量替换，脚本要求每个选择器恰好匹配 1 个规则块，否则整体放弃写入 |
| 与共享件字号脱节（卡内 20、KpiCard 16） | 已知差异，KpiCard 属通用件，另立项处理 |

## 验证口径

- `npm run lint:styles`：字号刻度、令牌来源、几何尺度全过
- `npm run typecheck`、`npm test`：不受影响但需回归
- 人工：`/dashboard` 逐区块看换行与溢出
