## 背景

试点目标：在真实数据页 `/tasks` 上验证「手写体 + 现有字号刻度」是否可用。上一步的实测结论是：14px 以上尚可、12px 标签发糊、700/800 会被浏览器合成加粗。这次只改字体，不动字号，因此必须先把两个会污染结论的基线问题修掉（EP 字号泄漏、UA 默认字号），并让伪粗体退出。

## 决策

### 1. 字体栈与作用域

- 数字：`TaskPilotLatin`（Cabin Sketch，唯一字重 700，woff2 140 KB）
- 英文 / 数字 / 特殊符号：`TaskPilotNaipao`（乐米小奶泡体，400，woff2 35 KB，用 `unicode-range` 限定在拉丁与符号区）
- 中文：`TaskPilotChinese`（乐米拾光手札体，400，woff2 2.5 MB，GB2312 6,763 字）
- 声明位置：`shared/styles/card-fonts.css`；令牌：`tokens.css` 的 `--font-card*` 与 `--app-font-card*`
- 作用域：`/tasks` 页面根（`task-workbench`）加 `task-font-pilot` 类，只在子树内把 `--app-font` 指向 `var(--app-font-card)`

为什么先从卡片字体层取而不是试点页自带 `@font-face`：字体已被提升为平台卡片字体（`frontend/AGENTS.md` 技术规范第 4 条），试点只应验证「这一页能不能吃这套字」，不应再复制一份字体栈，否则两处 `@font-face` 会漂移。

为什么不改全局 `--app-font`：试点要能一秒钟回滚，且 `/dashboard`、`/reports` 这类 12px 密集页先不动。

### 2. 为什么在子树里还要改 `--el-font-family`

`tokens.css` 里 `--el-font-family: var(--app-font)` 声明在 `:root`，`var()` 在声明处解析，所以只改子树的 `--app-font` 不会带动 EP 组件。试点作用域内 MUST 再声明一次 `--el-font-family: var(--app-font)`，让 EP 的表格、输入框、分页跟着换。

同理，试点作用域内的 `--app-size-*` 不动 —— 这是「只换字体」的硬约束。

### 3. 伪粗体：`font-synthesis: none` + 声明真实字重

三款卡片字体各只有一个真字重（Latin 700、Naipao 400、Chinese 400）。`@font-face` MUST 按真实字重声明，MUST NOT 用 `400 800` 这类区间——区间会让浏览器认为 700 已有真字形，从而**拒绝**合成加粗，需要加粗的位置就永远加不粗（试点时实测过：声明区间 + `font-synthesis: weight` 仍然渲染成 400 的粗细）。

作用域默认 `font-synthesis: none`：700 / 800 的节点按字重匹配回落到真字形，笔画不发糊。

唯一例外是 KPI 标签（总任务 / 执行完成 / 成功率 / 执行中 / 失效任务）：该处 `font-synthesis: weight` + 700，20px 下的合成加粗实测笔画仍然干净，比 400 有明显重量差（A/B 截图见交付说明）。其余位置若要加粗，需先换带粗字形的字体，不能靠合成。

代价：正文里 700 / 800 与 400 渲染一致，层级只能靠字号和颜色表达 —— 这正是本次要观察的点，写进验收。

### 4. Element Plus 字号映射

EP 出厂 `$font-size` 是 20 / 18 / 16 / 14 / 13 / 12，平台刻度是 12 / 14 / 16 / 20 / 24 / 32 / 48。逐档取其最接近且不破坏顺序的平台档位：

| EP | 出厂 | 映射 | 结果 |
|---|---|---|---|
| extra-large | 20 | `--app-size-lg` | 20（不变） |
| large | 18 | `--app-size-md` | 16（-2） |
| medium | 16 | `--app-size-md` | 16（不变） |
| base | 14 | `--app-size-sm` | 14（不变） |
| small | 13 | `--app-size-xs` | 12（-1） |
| extra-small | 12 | `--app-size-xs` | 12（不变） |

`large` 与 `medium` 都落到 16：平台刻度没有 18，取近值且不新增档位。副作用是 EP 的「大号」与「中号」同尺寸，目前没有组件同时依赖这两档做层级，可接受。

### 5. 两处越界字号

- `/tasks` 分页按钮（`.page-nav-btn`）：只声明了 padding / border / background，没写 `font-size` / `font-family`，落到 UA 默认的 13.33px + Arial。补 `font-family: var(--app-font)`、`font-size: var(--app-size-sm)`。
- `/dashboard` 编号徽标（`PartNumber.vue`）：`<text font-size="10">` 是 SVG 属性，CSS 门禁扫不到。改为模板不带属性、样式里 `font-size: var(--app-size-xs)`；徽标尺寸 20×20 容纳两位数字，12px 仍在框内。

## 风险与回滚

- 12px 标签（任务状态 pill、表头）辨识度下降是预期结果，用试点页面截图评估；不接受则整页回滚。
- 体积：2.6 MB 字体只在 `/tasks` 首屏加载（`font-display: swap`），不进其它路由的包。
- 回滚：删 `task-font-pilot` 类 + 删 `public/fonts/tasks-pilot/` + 删试点 CSS，其余改动（EP 映射、分页、徽标）是独立修复，不必回滚。

## 验证

1. `npm run lint:styles`（字号下限 / 令牌引用）
2. 真实页面截图：试点前后 `/tasks` 对照；`/dashboard` 徽标 12px 不溢出
3. CDP 采集：试点前后字号集合一致；`/tasks` 字体栈为试点栈、`/dashboard` 仍为鸿蒙
4. `font-synthesis` 计算值为 `none`
