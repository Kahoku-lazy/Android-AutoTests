## 1. 刻度补齐（B，先落令牌无消费方）

- [x] 1.1 `shared/styles/tokens.css` 新增间距刻度 `--space-2/6/10/12/14` 与别名 `--app-space-2/6/10/12/14`，同值加在既有规格原子区尾部；验证 `npm run lint:styles` 通过、批 2 颜色原子数不变
- [x] 1.2 新增行高刻度 `--line-height-flat/heading/compact/loose`（1 / 1.2 / 1.3 / 1.55）与 `--app-line-height-*` 别名；验证门禁批 2 无同名重复、`--app-*` 别名区结构一致
- [x] 1.3 新增字距刻度 `--tracking-tight/tighter/wide/wide-md/wider/widest` 与描边刻度 `--size-stroke-hairline/thin/base`（1 / 1.5 / 2px）；验证声明名符合规格命名（无模块前缀）、`npm run lint:styles` 通过

## 2. 结构收口（A）

- [x] 2.1 用一次性脚本按「模块作用域解析后的值」比对 11 个模块令牌文件与 `tokens.css`，产出删除清单（361 条）与保留清单（21 条皮肤）；验证抽检 10 条删除项与 5 条保留项、总数为 361/21
- [x] 2.2 清理 43 处字面量回退（33 处过期 + 10 处与现值一致但冗余）：`var(--x, 字面量)` → `var(--x)`，保留 `var(--x, var(--y))` 嵌套回退；验证 `npm run lint:styles` 批 3 悬空引用 0，重点确认 `--side-w` / `--device-table-min-width` / `--app-topbar-h` 三处
- [x] 2.3 按 2.1 清单删除 361 条同值声明，保留 21 条皮肤与 82 条模块自有令牌；无差异的 `knowledge-search` / `serial-log` / `task-list` 三个空令牌文件整体删除；验证 `npm run lint:styles` 通过、`git diff` 只删不增、改前/改后计算样式指纹 0 差异
- [x] 2.4 删除 `shared/styles/motion.css` 已死的 `.wb-btn--sunset` 块（第 1–17 行）；验证全仓 `wb-btn--sunset` 命中 0、`npm run lint:styles` 通过
- [x] 2.5 修 4 处存量裸色（`tokens/bug-manager.css:39-40` → `var(--comp-paper-mark-red)`，`tokens/device-pool.css:47-48` → `var(--c-device)`）；验证批 3 的「消费位置裸色字面量」由 4 降到 0
- [x] 2.6 `device-pool` 图标渐变令牌化：`tokens/device-pool.css` 新增 `--comp-device-icon-from/to`，`constants.ts` 改 `var()`，两色登记 `tests/token-values.json`；验证批 5 值已登记、页头图标渲染不变
- [x] 2.7 `cards.css` 与 `sketched-kit.css` 去几何真值：新增 `--comp-card-accent-offset-1/2/3`，`2.5px` 改 `var(--size-stroke-sketch)`，4 处 `1.5px dashed` 改 `var(--size-stroke-thin) dashed`；验证两文件自定义属性无颜色/px 真值、页面卡片外观不变

## 3. 字面量替换（B 消费侧）

- [x] 3.1 间距替换：把值为 `2/4/6/8/10/12/14/16/24/32/48px` 的 padding/margin/gap 替换为 `var(--app-space-*)`，多值逐段替换；验证软口径间距计数由 125 降到 40、`npm run lint:styles` 通过
- [x] 3.2 排版替换：行高 `1/1.2/1.25/1.3/1.4/1.5/1.55/1.7` 与字距 6 档替换为令牌；验证排版计数由 31 降到 2（仅 KpiCard 1.1、登录 Hero 1.15）
- [x] 3.3 描边与层叠替换：描边宽度 `1/1.5/2/2.5/3px` 改 `var(--size-stroke-*)`（含 `border` 简写约 244 处），`z-index: 1/2` 改 `var(--z-base)` / `var(--z-raised)`；验证描边计数 40→36（负 outline-offset 与无单位 SVG 除外）、z-index 6→3
- [x] 3.4 全量复核替换后的软口径分布：确认总数约 327 处、尺寸 246 处未动（C 档除外）；验证与 design D3 表一致

## 4. 门禁（D）

- [x] 4.1 在 `check-style-gates.mjs` 实现批 8「软口径基线」：固定属性集合与类别、按文件比较、`实际 > 基线` 失败、缺失基线按 0 失败、支持 `--update-baseline`；验证自造一处 `padding: 7px` 时 exit 1、删除后 exit 0
- [x] 4.2 生成并提交 `tests/style-literal-baseline.json`（门禁口径 332 处、60 个文件，按路径排序）；验证基线总数与 3.4 一致、`npm run lint:styles` 通过
- [x] 4.3 实现批 9「非令牌层自定义属性」：令牌层与 `style.css` 之外，自定义属性值出现颜色或 px 真值（`0px` 除外）即失败；验证 `--x: #fff` / `--x: 12px` 失败、`var()`/`calc()`/`color-mix()` 派生通过
- [x] 4.4 实现批 10「脚本色值」：扫 `.ts` / `.js` 与 `.vue` 的 `<script>` 的 `#hex` 与 `rgb()`，白名单为 3 个图表色表加沙箱文档外壳 `report-html.ts`；验证 `device-pool/constants.ts` 已不命中、`TaskCountBars.vue` 的轴色已收进 `task-stats.ts`、图表三文件通过
- [x] 4.5 把批 3 的「消费位置裸色字面量」由提示改为阻断（当前为 0）；验证清零后通过、临时写回一处裸色时失败
- [x] 4.6 门禁自检：在 `modules/serial-log/index.style.css` 临时加 `gap: 7px`、`modules/dashboard/helpers/chartTheme.ts` 之外加 `#ffffff`、`shared/styles/cards.css` 加 `--x: 2px`，三处均应失败；撤销后 exit 0

## 5. 文档同步

- [x] 5.1 更新 `.agents/lint/frontend-style.md`：补批 8–10 的规则、基线文件位置与更新命令、扫不到的边界（transform 内值、尺寸档缺失）
- [x] 5.2 更新 `frontend/AGENTS.md` §5「现状」一句：由「仍有多处字面量」改为「软口径已建基线、只降不增；尺寸刻度待补」，并写明模块令牌「只覆盖差异」
- [x] 5.3 检查 `.agents/docs/glossary/frontend.md` 是否描述令牌自持语义，若有过期表述同步更新；验证相关表述与 delta spec 一致

## 6. 全量验证与交付

- [x] 6.1 跑 `npm run lint:styles`、`npm run typecheck`、`npm test`、`npm run build`；四项全绿
- [x] 6.2 用系统 Edge + 真实后端数据渲染 5 个受保护页（dashboard / tasks / devices / ops-users / ai-assistant）与登录页，改动前后各取 1440 宽截图与「全元素计算样式指纹」：**6 页样式元组与关键选择器差异均为 0**，受保护页控制台 0 报错；截图存 `temps/shots/{before,after}-*.png`
- [x] 6.3 评审 `git diff`：`style-literal-baseline.json` 只有新增文件无上调增行；`tokens/*.css` 的删除行均为同值项；无新增颜色原子
- [x] 6.4 `openspec validate enforce-token-first` 通过；`python -m run check` 通过（若本机可跑）；变更状态与 tasks 勾选一致
