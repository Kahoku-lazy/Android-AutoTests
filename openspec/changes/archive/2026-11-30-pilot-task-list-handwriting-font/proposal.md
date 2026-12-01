## Why

任务清单（`/tasks`）是平台文字量最重的页面：192 个可见文本节点、13 种字号×字重组合、9 列数据表，12px 的标签、14px 的表格正文与 32px 的 KPI 挤在同一屏。要判断「手写体能否上真实数据页」，只做静态样张不够，必须在一个真实页面上只换字体、不换字号跑一遍。

同时，页面字体基线本身有三处缺口，会直接干扰这次试点的判断，也挡住以后任何字号调整：

1. **Element Plus 的字号没接令牌**：`tokens.css` 只映射了 `--el-font-family`，没有 `--el-font-size-*`，表格正文、分页、小号控件一直在吃 EP 出厂值（14 / 13 / 12px），改 `--app-size-*` 时会「半生效」。
2. **有越界字号绕过了门禁**：`/dashboard` 的 SVG 编号是 `font-size="10"`（属性而非 CSS，门禁查不到）；`/tasks` 的分页按钮没写 `font-size` / `font-family`，落到浏览器 UA 默认的 13.33px + Arial，换字体也换不到它。
3. **700 / 800 全是伪粗体**：`/tasks` 有 36 个 700、22 个 800，而候选字体在中文上只有 400 真字形，浏览器会合成加粗，小字号发糊。

## What Changes

- **试点范围只有一个页面**：`/tasks` 全页启用卡片字体栈（`TaskPilotLatin` 数字 / `TaskPilotNaipao` 英文与符号 / `TaskPilotChinese` 中文），**字号一个不动**，不改任何其它页面。
- 字体由平台共享层提供：`shared/styles/card-fonts.css` 声明三款 `@font-face`，`tokens.css` 提供 `--font-card*` 与 `--app-font-card*` 别名；试点文件只做页面级开关（`--app-font: var(--app-font-card)`），**不自带 @font-face**。
- 试点页 `MUST` 关闭字体合成（`font-synthesis: none`），让 700/800 落到真字形，不允许浏览器伪造加粗；KPI 标签是唯一例外（20px / 700 / 允许合成）。
- `tokens.css` `MUST` 补齐 `--el-font-size-*` 六个档位到 `--app-size-*` 的映射（`extra-large`→`lg`、`large`/`medium`→`md`、`base`→`sm`、`small`/`extra-small`→`xs`）。
- 分页按钮 `MUST` 显式声明 `font-family: var(--app-font)` 与 `font-size: var(--app-size-sm)`，不再依赖 UA 默认。
- 仪表盘 SVG 编号的 10px `MUST` 改为 `var(--app-size-xs)`（12px）并走 CSS，不再用 SVG 属性写字号。
- 字体文件随前端 `public/fonts/tasks-pilot/` 分发，断网可用；不引入 CDN。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `frontend-l0-design-tokens`: 新增 Element Plus 字号映射要求；把 12px 下限的判定范围从 CSS 扩到 SVG 文本属性
- `task-list-module`: 新增任务清单页试点字体的行为要求（只换字体、不换字号、禁合成粗体）

## Impact

- 前端：`shared/styles/tokens.css`、`shared/styles/card-fonts.css`、`modules/task-list/**`、`modules/dashboard/components/PartNumber.vue`、`public/fonts/tasks-pilot/**`
- 体积：卡片字体 woff2 合计约 2.8 MB（Cabin Sketch 140 KB + 乐米小奶泡体 35 KB + 拾光手札 2.5 MB），仅 `/tasks` 路由实际加载
- 风险：12px 标签与表头辨识度下降；回滚只需移除试点页的 class 与字体文件引用
- 不影响后端、接口与数据
