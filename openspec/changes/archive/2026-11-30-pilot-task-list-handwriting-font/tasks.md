## 1. 基线修复

- [x] 1.1 `shared/styles/tokens.css`：新增 `--el-font-size-extra-large / large / medium / base / small / extra-small` 六个映射，全部 `var(--app-size-*)`
- [x] 1.2 `modules/task-list/components/TaskBoard.vue`：`.page-nav-btn` 补 `font-family: var(--app-font)` 与 `font-size: var(--app-size-sm)`
- [x] 1.3 `modules/dashboard/components/PartNumber.vue`：模板去掉 `font-size="10"` 属性，样式改为 `font-size: var(--app-size-xs)`
- [x] 1.4 `modules/dashboard/DashboardView.style.css`：`.part-card__stamp` 与 `.trend-scope button` 补 `font-family: var(--app-font)`

## 2. 试点字体

- [x] 2.1 拷贝 `cabin-sketch.woff2`（140 KB）与 `lemi-shiguang.woff2`（2.5 MB）到 `frontend/public/fonts/tasks-pilot/`
- [x] 2.2 新增 `modules/task-list/task-font-pilot.css`：`.task-font-pilot` 作用域（`--app-font: var(--app-font-card)`、`--el-font-family`、`font-synthesis: none`）
- [x] 2.3 `modules/task-list/index.vue`：根节点加 `task-font-pilot` 类，并在 script 中 import 试点样式
- [x] 2.4 `modules/task-list/components/TaskStatsStrip.vue`：KPI 标签 20px / 700（允许合成加粗）、备注 16px，主数值 32px 不动
- [x] 2.5 字体上收到平台卡片字体层：`shared/styles/card-fonts.css` 三款家族（`TaskPilotLatin` / `TaskPilotNaipao` / `TaskPilotChinese`）+ `tokens.css` 的 `--font-card*` / `--app-font-card*`；试点文件不再自带 `@font-face`
- [x] 2.6 补齐第三款字体 `lemi-naipao-latin.woff2`（35 KB，`unicode-range` 限拉丁与符号）

## 3. 验证

- [x] 3.1 `cd frontend && npm run lint:styles` 通过（字号下限、令牌引用、几何尺度）
- [x] 3.2 `npx vue-tsc --noEmit` 通过
- [x] 3.3 CDP 采集试点前后 `/tasks` 的可见文本字号集合：`12 / 14 / 16 / 24 / 32` 一致（唯一变化是分页按钮 13.33px → 14px，属基线修复）
- [x] 3.4 字号全集：`/tasks` 与 `/dashboard` 不再出现 13.33px / 10px（dashboard 现为 12 / 14 / 16 / 20 / 24 / 32）
- [x] 3.5 `/tasks` 字体栈以 `TaskPilotLatin` 开头（165 个文本节点）；侧栏与 `/dashboard` 仍为 `HarmonyOS Sans SC`
- [x] 3.6 `/tasks` 计算 `font-synthesis` 为 `none`；700/800 节点不再合成加粗
- [x] 3.7 截图对照：试点前后 `/tasks`；`/dashboard` 编号徽标 12px 不溢出（文本 14px < 徽标 20px）
- [x] 3.8 字体走 `/fonts/tasks-pilot/*.woff2` 本地分发（`document.fonts.check` 为 true，无外部域名）

## 4. 收尾

- [x] 4.1 `openspec validate pilot-task-list-handwriting-font`
- [x] 4.2 交付说明：试点截图 + 12px 可读性结论 + 是否推广的建议
