## 目标

把 `ops-console` 的表格皮肤从「模块私有覆写」提升为「共享 skin」，再按需求方口径把指标卡改成白底小影；两者都先在 `bug-manager` 试点，其余模块不动。

## 皮肤口径（来源：`ops-console/table.style.css` 的计算结果）

| 维度 | flat 取值 | 说明 |
| --- | --- | --- |
| 表纸底 | `--color-white` | ops 用白底，与纸面 `--color-lime-97` 区分 |
| 表纸影 | `none` | ops 关掉硬影；flat 沿用 |
| 表头下框 | `1px` 墨 14% | ops `--ops-stroke` + `--hairline-faint` |
| 表头字重 | `600` | ops 源码写 `400`，但被 `.wb-shell .ac-table` 的 `!important` 覆盖，**实测 600**；flat 按实测对齐 |
| 表头字号 | `20px`（`--app-size-sm`） | ops 表头大于值，与 doodle 文档的 16/20 相反 |
| 表头对齐 | 居中 | ops `text-align: center` |
| 表头字距 | 继承 `.08em` | ops 未重置，flat 同样不重置 |
| 单元格字号 | `16px`（`--app-size-xs`） | 同上，与文档相反 |
| 单元格 padding | `13px 12px` | ops `--space-cell-y/x` |
| hover 底 | accent 混 12% 白 | ops 用 `--c-ops` 12%；共享版按 `--sketch-accent` 注入，缺省墨 |

## 指标卡 flat 口径（来源：需求方 2026-12-07 指定）

| 维度 | 常规（paper） | flat |
| --- | --- | --- |
| 卡底 | `var(--comp-card-bg)`（纸色） | `var(--comp-kpi-flat-bg)`（纯白） |
| 硬影 | 三阶 `4/8/12px`，accent 混 42/20/8% | 单阶 `3px 3px 0 0`，accent 混 38% |
| hover 影 | 三阶 `5/9/13px` | 单阶 `4px 4px 0 0` |
| 描边 / 圆角 / 倾斜 / 形状块 / 数字渐变 | 不变 | 不变 |

## 关键决策

**D1：皮肤走 `skin` prop，不用第二个组件。**
`AppTable` 已是全站唯一表格组件（9 模块 14 处），再加一个 `FlatTable` 会重复列构建、插槽与透传逻辑。备选「新组件」否决：会立刻产生第二份 `buildColumns` 与第二套插槽契约。

**D2：默认值必须是 `paper`。**
试点只改一页，其余 8 个模块不得受影响。`skin` 缺省 `paper` 时 `AppTable` 的 DOM 与 class 与改动前完全一致（只多一个可选修饰类），可视为零风险回退点。

**D3：令牌落 `shared/styles/tokens.css`，不落模块 token 文件。**
皮肤是跨模块共享件，落在模块 token 会触发「跨边界借用」（`shared/check-style-gates` 批 3 G6）。命名统一 `--comp-table-flat-*`，与既有 `--comp-table-row-*` 同族。

**D4：字号档原样照搬 ops，不先「修正」成文档口径。**
试点目的是验证外观是否就是需求方要的样子。若此时把 20/16 改成 16/20，验证结果就不再对应 ops 模板。文档口径的冲突留到全站推广时统一裁决（`tasks.md` 4.3）。

**D5：只删 `bug-manager` 里与皮肤冲突的覆写，不顺手清理无关死代码。**
`.bug-task-link`、`.doodle-btn.bug-sync-btn` 等残留与本次皮肤无关，混进来会让 diff 无法判断「哪些改动影响了外观」。另开清理。

**D6：20px 表头下，`关联任务` / `状态` 两列加宽（156→176、124→140）。**
实测 `关联任务` 表头内容宽 143px、列内容区只有 132px，20px 字号 + 继承 `.08em` 字距会截断成「关联…」。这是字号换挡的连带成本，属试点必须一起解决的问题；其余 4 列余量足够。

**D7：指标卡也走 `skin` prop，不直接改 `.d-card--accent`。**
`d-card--accent` 目前只有 `KpiCard` 一个消费方，但它是全局类；直接改会把「收小阴影」变成全站不可回退的改动。加 `skin` 后同样可一个属性回退，且将来 `AppCard` / `SketchCard` 若也要白底，可复用同一命名。

**D8：flat 卡保留 `2.5px` 彩边，只收「厚度」。**
需求方要的是「白底 + 阴影小一点」，不是去装饰。彩边是该卡唯一的识别点，去掉会让四张卡在纸面上失去边界；故只把三阶硬影压成单阶 3px。

**D9：阴影缩小用单阶而非「三阶等比缩小」。**
三阶（4/8/12）即便等比缩到 2/4/6 仍有 6px 外扩，视觉上还是「厚」。单阶 3px 才对应「阴影区域小一点」的诉求。

## 风险与回退

| 风险 | 处置 |
| --- | --- |
| flat 白底与 BUG 页纸面卡不协调 | 试点截图评估；不满意即删 `skin="flat"` 一行，其余改动可保留 |
| 20px 表头撑破固定列宽 | 实测 `关联任务` 需要 143px，原列内容区 132px；已加宽到 176 / 140，6 列表头均无截断 |
| `!important` 与既有全局规则打架 | flat 规则选择器带 `.ac-table-wrap--flat`，优先级高于 `.wb-shell .ac-table`，只影响该页 |
| 白底卡在纸面 section 里边界变弱 | 保留 `2.5px` 彩边（D8）；截图确认四张卡仍可辨 |
| 其他模块误受影响 | 两个组件的 `skin` 都缺省 `paper`，flat 规则分别以 `.ac-table-wrap--flat` / `.kpi-card--flat` 限定 |

## 验证口径

- `npm run lint:styles`：令牌层外零字面量、模块内零令牌重定义、无未登记圆角/裸时长。
- `npm run typecheck`：两个 `skin` prop 类型不引入 `any`。
- 截图：`/bugs` 1440 与 `/ops/model-configs` 1440 并排，表头字重/字号/下框/padding 应一致。
- 指标卡：`/bugs` 四张卡计算样式为白底 + `3px` 单阶影；`/dashboard`、`/devices` 的卡仍为纸色 + 三阶影。
- 回归：不传 `skin` 的页面（`/reports`、`/devices`、`/tasks`、`/dashboard`）截图应与改动前一致。
