## 1. 字号刻度

- [x] 1.1 `tokens.css`：`--font-size-xs` 12 → 16、`--font-size-sm` 14 → 20；`md` / `lg` / `xl` / `2xl` / `42` / `3xl` 值不动。验证：`grep -n "font-size-\(xs\|sm\)" frontend/src/shared/styles/tokens.css`
- [x] 1.2 `style.css`：`body` 增加 `font-weight: 700`，`font-size` 仍取 `--app-size-sm`。验证：CDP 读取 `body` 计算样式为 20px / 700
- [x] 1.3 `tokens.css`：`--el-font-size-*` 六档重排为 `xl / lg / sm / sm / xs / xs`，保持单调。验证：CDP 读 `/tasks` 表格正文 = 20px、分页文案 = 16px
- [x] 1.4 侧栏自身层级：一级导航 `lg`(20)、分组标题 / 子项 / Badge `md`(16)。验证：侧栏截图与计算值

## 2. 字重口径

- [x] 2.1 全局 `body { font-synthesis: weight }`（与 1.2 同一次改动）。验证：`/tasks` 700 节点计算值 `font-synthesis: weight`
- [x] 2.2 `modules/task-list/task-font-pilot.css`、`shared/styles/cards.css`、`shared/styles/workbench-theme.css`、`shared/components/SketchCard.vue`：`font-synthesis: none` → `weight`。验证：全仓 `grep -rn "font-synthesis" frontend/src` 不再出现 `none`

## 3. 表单控件字体

- [x] 3.1 `style.css`：`.el-input__inner` / `.el-textarea__inner` / `.el-range-input` 声明 `font-family: inherit`。验证：`/bugs` 与 `/ops/users` 的输入框计算首族 = `TaskPilotNaipao`

## 4. 副作用收尾

- [x] 4.1 `views/LoginView.vue` 页脚「字体」文案改为「乐米拾光手札体 / 乐米小奶泡体」。验证：登录页截图
- [x] 4.2 截断影响盘点：`/tasks` 18 → 41，`/bugs` 65 不变，`/ai-assistant` 0 → 2，`/dashboard` 2 不变。验证：`temps/count-truncation.mjs` 输出记入 proposal Impact

## 5. 规格与文档

- [x] 5.1 `frontend-l0-design-tokens` delta：移除鸿蒙承载需求，新增「默认 UI 字体为手写体栈」「字号刻度为三档」两条；字号下限 12 → 16；EP 映射表重排
- [x] 5.2 `task-list-module` delta：试点作用域转 no-op、`font-synthesis` 改 `weight`、字号跟随全局三档
- [x] 5.3 模块 delta：`bug-ticket-management` / `device-pool-table` / `serial-log-module` / `ops-model-config` / `ops-user-console` / `frontend-doodle-kpi-card` / `frontend-doodle-sketched-ui-kit` / `frontend-l5-overlay` 的字号断言改到 16 / 20 口径
- [x] 5.4 `frontend/AGENTS.md` 技术规范：字体四支改为「默认手写体栈 + 鸿蒙兜底 + 品牌字」，并补字号三档与字重口径
- [x] 5.5 `doodle-craft` 参考：`references/tokens.md` §1.4 字号刻度表与 §1.5 字体层级/字体族表、`SKILL.md` 风格段与硬规则 2、`references/components/layout.md` 与 `cards.md` 的字体条目
- [x] 5.6 `openspec validate handwriting-font-and-type-scale` 通过

## 6. 验收

- [x] 6.1 `cd frontend && node tests/check-style-gates.mjs`：批 1 / 1b / 2 / 3 / 4 全通过
- [x] 6.2 `cd frontend && npx vitest run`：95 文件 / 590 条通过
- [x] 6.3 逐页实拍：登录页、`/dashboard`、`/tasks`、`/bugs`、`/cases`、`/ai-assistant` 无溢出、无重叠、无 13px 泄漏
- [x] 6.4 CDP 计算值：`body` 20 / 700、表格 20、列头 16、标题 24、侧栏 20 / 16
