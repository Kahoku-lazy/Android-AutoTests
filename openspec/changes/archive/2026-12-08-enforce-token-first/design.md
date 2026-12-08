## Context

见 `proposal.md` — Why。当前事实（2026-12-07 审计，基线 `d7c26205`）：

- 软口径字面量 448 处 / 68 文件（审计口径）：尺寸 246、间距 125、排版 31、描边 40、z-index 6。
- 11 个模块令牌文件覆盖 382 条平台同名令牌，其中 361 条解析值与平台相同；21 条是真实皮肤（`backdrop` 4、`dashboard` 3、`ops-console` 14；dashboard 的第 3 条是依赖白卡上游的派生别名 `--comp-card-bg`）。
- 33 处 `var(--x, 旧值)` 与平台现值冲突；`motion.css` 5 条裸色在门禁盲区；4 处存量裸色；`device-pool` 图标渐变 2 个未登记色。
- 门禁 `check-style-gates.mjs` 只扫 `.vue` / `.css` 的声明值，跳过自定义属性声明，不扫 `.ts`，且软口径无基线。

约束：`frontend-l0-design-tokens` 现行规格要求模块令牌「自持全部同值真值」，本次按需求方裁决改为「只覆盖差异值」（见 delta spec）。改动必须等值——渲染结果逐像素不变。

## Goals / Non-Goals

**Goals:**

- 令牌语义改为「平台单一来源 + 模块只覆盖差异」，删除 362 条同值重写。
- 补齐间距 / 行高 / 字距 / 描边刻度，把 448 处字面量降到约 327 处（B 档覆盖 121 处），门禁基线另含 `outline-offset` 等共 332 处。
- 让门禁能持续约束软口径：按文件基线只降不增、非令牌层自定义属性无真值、`.ts` 色值白名单。
- 全部为等值替换与死代码删除，页面计算样式不变。

**Non-Goals:**

- 不做尺寸刻度（C 档）：245 处 width/height 字面量保留并进入基线，待单独变更处理。
- 不做视觉改版：不重命名既有令牌、不改任何取值、不动页面结构。
- 不处理 `device-pool/constants.ts` 的表格 px 常量与动效时长（属尺寸 / 动效刻度，归 C 档后续）。
- 不改业务代码、接口、路由与测试断言（仅新增门禁测试资产）。

## Decisions

### D1 令牌语义：差异覆盖，不是全量自持

模块令牌文件只保留「解析值与平台不同」的同名声明，其余继承 `:root`。删除前用脚本比较 `var()` 解析后的值（不是字符串），确保等值；`--rv-*` / `--ops-*` 这类模块自有令牌保留。

- 备选：保留自持（零规格改动）——放弃「改一次生效」，退回审计现状。
- 备选：全部改模块前缀（`--comp-ops-*`）——改动面最大，与在途变更冲突高，否决。

**效果**：`bug-manager` 等 10 个模块的 `--ink` / `--app-space-md` 等改由 `:root` 提供（同值）；`ops-console` 的 14 条皮肤、`dashboard` 白卡（含派生别名 `--comp-card-bg`）、`backdrop` 彩笔仍由模块文件覆盖。

### D2 等值判定与删除清单

| 文件 | 覆盖平台名 | 同值（删除） | 皮肤（保留） |
|---|---|---|---|
| `tokens/ai-assistant.css` | 38 | 38 | 0 |
| `tokens/bug-manager.css` | 37 | 37 | 0 |
| `tokens/case-manager.css` | 27 | 27 | 0 |
| `tokens/dashboard.css` | 51 | 48 | 3 |
| `tokens/device-pool.css` | 45 | 45 | 0 |
| `tokens/knowledge-search.css` | 24 | 24 | 0 |
| `tokens/ops-console.css` | 44 | 30 | 14 |
| `tokens/report-generator.css` | 28 | 28 | 0 |
| `tokens/serial-log.css` | 43 | 43 | 0 |
| `tokens/task-list.css` | 41 | 41 | 0 |
| **合计** | **382** | **361** | **21** |

删除后保留模块自有令牌 82 条（`--assistant-*`、`--rv-*`、`--ops-*`、`--dash-*`、`--device-*` 等）；无差异的 `knowledge-search` / `serial-log` / `task-list` 三个令牌文件整体删除，`main.ts` 同步移除 import。

### D3 刻度补齐（B 档，`tokens.css`）

| 类别 | 新增令牌 | 替换后剩余字面量（审计口径） |
|---|---|---|
| 间距 | `--space-2/6/10/12/14` + `--app-space-2/6/10/12/14`（与既有 4/8/16/24/32/48 构成 2px 步进） | 40（定位偏移、1/3/5/7px 等一次性构图值） |
| 行高 | `--line-height-flat: 1`、`--line-height-heading: 1.2`、`--line-height-compact: 1.3`、`--line-height-loose: 1.55`（+ `--app-line-height-*` 别名） | 2（1.1 / 1.15，KpiCard 与登录 Hero 专属） |
| 字距 | `--tracking-tight: -0.02em`、`--tracking-tighter: -0.03em`、`--tracking-wide: 0.03em`、`--tracking-wide-md: 0.04em`、`--tracking-wider: 0.06em`、`--tracking-widest: 0.08em` | 0 |
| 描边 | `--size-stroke-hairline: 1px`、`--size-stroke-thin: 1.5px`、`--size-stroke-base: 2px`（2.5 / 3 已有）；`border` 简写里的宽度一并替换（约 244 处，不在审计口径内） | 36（负 `outline-offset`、无单位 SVG `stroke-width`） |
| z-index | 无新增：`1 → --z-base`、`2 → --z-raised` | 3（20 / 90 / 100，按规格登记为单例） |
| 尺寸 | 无（C 档） | 246 |

替换按「值 → 令牌」映射机械执行；同一声明内多个值逐段替换（如 `padding: 6px 12px` → `var(--app-space-6) var(--app-space-12)`）。等值替换不改像素。

### D4 结构收口清单（A 档）

1. 33 处过期回退：`var(--x, 旧值)` → `var(--x)`，保留 `var(--x, var(--y))` 嵌套回退。
2. `motion.css:1-17`：删除已死的 `.wb-btn--sunset` 块（全仓仅定义处出现），消除 5 条裸色。
3. 4 处存量裸色：`tokens/bug-manager.css:39-40` 的 `#f56b6a` → `var(--comp-paper-mark-red)`；`tokens/device-pool.css:47-48` 的 `#6bcb77` → `var(--c-device)`。
4. `device-pool` 图标渐变：`tokens/device-pool.css` 新增 `--comp-device-icon-from: #95d5b2`、`--comp-device-icon-to: #52b788`，`constants.ts` 改为 `linear-gradient(135deg, var(--comp-device-icon-from), var(--comp-device-icon-to))`，两色登记 `token-values.json`。
5. `cards.css`：`2.5px` → `var(--size-stroke-sketch)`；三层硬影的 `4px/8px/12px` → 新增 `--comp-card-accent-offset-1/2/3`；`--card-pad: 0px` 保留结构性零值。
6. `sketched-kit.css`：4 条 `1.5px dashed` → `var(--size-stroke-thin) dashed`。
7. `style.css` 8 处过期回退一并清理（弹窗圆角/描边/阴影的旧值）。

### D5 门禁算法（D 档）

在 `check-style-gates.mjs` 增加三批与一条 6c 校验，沿用现有 `walk` / `styleBlocks`：

- **批 6c 差异覆盖**：扫描 `shared/styles/tokens/{module}.css`，凡与平台同名且解析值相同的声明即失败（同值必须继承），把「只覆盖差异」变成硬约束。

- **批 8 软口径基线**：统计 `.vue` / `.css`（排除 `shared/styles/tokens*`、`style.css`）中的间距、尺寸、行高/字距、描边宽度、z-index 字面量；类别与属性集合固定（见 D3 表）；每文件每类计数与 `tests/style-literal-baseline.json` 比较，`实际 > 基线` 失败，`实际 < 基线` 提示可下调。基线缺失按全 0 判定并失败；`--update-baseline` 重写文件。
- **批 9 非令牌层自定义属性**：排除令牌层与 `style.css`，扫 `.vue` / `.css` 的 `--x: value`；值中出现颜色字面量或 px 字面量（`0px` 除外）即失败。派生式（`var()` / `calc()` / `color-mix()`）通过。
- **批 10 脚本色值**：扫 `.ts` / `.js` 与 `.vue` 的 `<script>` 中的 `#hex` / `rgb()`；白名单为 3 个图表色表（`chartTheme.ts`、`bugDistribution.ts`、`task-stats.ts`）与沙箱文档外壳 `shared/helpers/report-html.ts`。
- **批 3 存量裸色转阻断**：`consumptionLiterals` 命中数由「提示」改为失败（本次清零后成立）。
- 基线文件结构：`{ version: 1, files: { "<相对路径>": { spacing, size, typography, border, zIndex } } }`，按路径排序，便于 diff。

局限（记录在 lint 文档）：只覆盖声明级字面量，不覆盖 `transform: translateY(6px)` 这类函数内值；尺寸档位仍缺，245 处尺寸字面量在基线内不动。

### D6 与在途变更的合并策略

`add-frontend-controls-pool`（0/35）计划扩 `check-style-gates.mjs` 批 7 与 `controls.css`；`rework-ops-controls-shared`（50/51）已改 `controls.css` 与 `tokens.css`。本变更的批 8–10 追加在批 7 之后，基线只覆盖当前树；合并顺序按「先本变更、后 controls-pool」重生成基线，避免基线把对方新增字面量也锁进去。

## 模块防火墙自检

- 不涉及后端：无 `backend/apps` 改动、无跨 App import、无数据库写入、无 API/接口变化。
- 前端边界：只改 `shared/styles`、`shared/components`、`modules/**` 的样式与 `modules/device-pool/constants.ts` 的字符串；不新增模块间 import，不改路由与组件契约。
- 令牌层只新增取值与既有取值等价的刻度声明，不引入新色值原子（仅 `device-pool` 两个模块令牌色，登记 `token-values.json`）。

## Risks / Trade-offs

- [删除同值声明后继承关系变化] → 等值判定必须按**模块作用域**解析（模块内被覆盖的上游令牌会改变派生别名的结果）。实做时先用全局解析误删了 dashboard 的 `--comp-card-bg`，导致白卡变纸色，已由「改前/改后计算样式指纹」比对发现并按作用域重算恢复；批 6c 也改为按模块作用域判定。
- [回退值删除后令牌在 Teleport 场景缺失] → 门禁批 3 的悬空引用检查覆盖注入点；重点检查 `--side-w` / `--device-table-min-width` / `--app-topbar-h` 三个运行时注入项。
- [基线被顺手调高] → 基线更新必须与命中数下降同一 diff；评审看 `style-literal-baseline.json` 的增行是否为 0。
- [`.ts` 色值扫描误报测试夹具或开发页] → 白名单只 3 个图表文件；先跑一次全量确认无第四处（审计已确认）。
- [与在途变更冲突] → 按 D6 顺序合并；`tokens.css` 新增段插在规格原子区尾部，减少 diff 冲突。
- [视觉回归] → 等值替换理论零变化；仍按 6 个代表页（dashboard / tasks / devices / ops / ai-assistant / login）做 1440 宽截图对比，diff 只允许来自字体渲染差异。

## Migration Plan

1. 先落 B 的刻度声明（无消费方，门禁不动）。
2. 再做 A 的删除与替换（每步 `npm run lint:styles`）。
3. 用 `--update-baseline` 生成基线并提交。
4. 最后启用 D 的新门禁批次并跑全量验证。
5. 回滚：单次 revert 即可恢复样式与门禁；基线文件随变更新增，回滚后旧门禁不读取它。
