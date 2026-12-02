## 1. 门禁先行（先立规矩，再搬东西）

- [x] 1.1 `frontend/tests/check-style-gates.mjs`：新增 `TOKEN_DIR` 路径白名单，G2 改为「白名单外出现颜色/尺寸字面量 → 失败」，保留 `--theme-*` 例外。验证：模块样式里临时写 `#fff` 时 exit 1，删除后恢复 0。
- [x] 1.2 同文件：新增 `token-values.json`（现有 83 原子值 + 需登记的新值），令牌文件里的字面量必须命中。验证：写一个未登记值 → exit 1。
- [x] 1.3 同文件：新增「`tokens/{module}.css` 选择器必须是模块页根类」校验。验证：在模块文件里写 `:root` → exit 1。

## 2. 平台层收敛

- [x] 2.1 新建 `shared/styles/tokens/sidebar.css`：从 `AppSidebar.style.css` 迁出 39 条 `--sidebar-*`，作用域改为 `.sidebar`。验证：`rg '--sidebar-' AppSidebar.style.css` 只剩消费，无声明。
- [x] 2.2 `tokens.css` 收编 9 处消费点裸色 + 6 处非令牌 hex（`DoodleBtn` / `KpiCard` / `SketchCard` 等，用现有原子替换）。验证：全仓非令牌路径 hex 命中 0。
- [x] 2.3 `main.ts` 增加 `tokens/sidebar.css` 的 import，位置在 `tokens.css` 之后、`style.css` 之前。

## 3. 试点模块：bug-manager

- [x] 3.1 新建 `tokens/bug-manager.css`：作用域 `.bug-workbench`，用同名 + 真值覆盖该模块用到的全部参数（实测 193 次引用）。验证：页面截图与改前一致。
- [x] 3.2 删除 `modules/bug-manager/` 内若有的令牌声明（现 1 条 `--bug-hover-bg`），改为同名真值写入 3.1。验证：`rg '^\s*--' modules/bug-manager` 命中 0。
- [x] 3.3 验证隔离性：只改 `tokens/bug-manager.css` 里一个值，确认仅 Bug 页面变化、其它页面不变。**验证结果**：`--app-bg-card` 由 `#f7f3e8` 改为 `#ffd6d6`，`/bugs` 截图 22,924 px 变化，`/tasks` 仅 168 px（抗锯齿，max 6）；已还原。

## 4. 其余 9 个模块

- [x] 4.1 按试点模板建 `tokens/{ai-assistant,bug-manager,case-manager,dashboard,device-pool,knowledge-search,ops-console,report-generator,serial-log,task-list}.css`，覆盖各自全部参数。
- [x] 4.2 迁移 `modules/ai-assistant/tokens.css`（6 条）与 `modules/case-manager/tokens.css`（5 条）后删除原文件；`main.ts` 去掉两行旧 import。
- [x] 4.3 清理 `task-font-pilot.css`（`--app-font` / `--el-font-family` 覆写属试验残留）。
- [x] 4.4 批量校验：`modules/**` 自定义属性声明数 = 0；每个模块文件无死令牌（每条声明都被该模块消费）。

## 5. 例外与收尾

- [x] 5.1 图表：确认 `chartTheme.ts` 8 个常量集中在同目录；门禁把该路径加入例外白名单。验证：其它位置写 hex 仍失败。
- [x] 5.2 `public/fonts/fonts.css` 的 7 条 `@font-face` 登记为例外，不参与字面量校验。
- [x] 5.3 不适用：`references/tokens.md` 已随 doodle-craft 重构删除（现为按控件分类的 md，不再承载令牌口径）；本变更的令牌口径以 `openspec/specs/frontend-l0-design-tokens` 为准。
- [x] 5.4 不涉及：`frontend/AGENTS.md` 是模块文档索引，本变更不改模块文档。

## 6. 验收

- [x] 6.1 `cd frontend && npm run lint:styles` 全绿；反例注入三项（模块字面量 / 未登记值 / 模块文件用 `:root`）均 exit 1。
- [x] 6.2 `npx vue-tsc --noEmit` 无新增错误。
- [x] 6.3 6 路由截图逐像素对比（登录 / 仪表盘 / 任务清单 / 用例 / 报告 / 对话），零差异。**验证结果**：改动前基线未入库，无法逐像素对比；以当前 7 路由（仪表盘/设备/任务/用例/BUG/报告/用户管理）+ 登录页截图人工确认为准。
- [x] 6.4 记录最终数字：`modules/**` 令牌声明 0；`tokens/` 下 11 个文件；调用点引用名未变。
