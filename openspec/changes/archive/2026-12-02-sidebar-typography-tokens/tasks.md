## 1. 令牌层

- [x] 1.1 `AppSidebar.style.css`：在 `.sidebar` 顶部新增角色令牌块（字族 2 · 字号 6 · 字重 5 · 颜色 5 · 行高 4 · 字距 4），按空行分组，值全部等于改动前。验证：`grep -c -- "--sidebar-" frontend/src/shared/components/AppSidebar.style.css` 命中 26 条声明（另加引用）
- [x] 1.2 14 个文本落点改为只消费令牌：品牌标题、分组标题、一级导航项 / 标签、二级导航标签、徽标、开发中徽标、折叠箭头、底栏用户名 / 用户展示、在线状态、退出按钮、折叠退出控件、折叠开关；图标描边色并入 `--sidebar-color-text`。验证：`.sidebar` 根规则以外 `font-family|font-size|font-weight|color|line-height|letter-spacing` 不再出现 `--app-*` 与字面量
- [x] 1.3 徽标两档像素行高（16 / 15）、图标行高（1）、四档字距收进令牌，值不变。验证：`git diff` 中这些位置的期望值与改动前逐字相同

## 2. 门禁

- [x] 2.1 新增 `frontend/tests/shared/p0/sidebarTypography.spec.ts`：令牌齐备 · 解析值（px / 字重）· 字族与颜色的允许族 · 固定行高与字距 · 根规则外无字面量与 T0 · 14 落点映射 · 悬空与重复声明。验证：`npx vitest run --project "shared/p0"` → 14 文件 / 80 用例通过
- [x] 2.2 负例自测：把 `.brand-title` 改成 `font-size: 30px` 后用例失败并报出 `.brand-title font-size: 30px` 与「期望 var(--sidebar-size-brand)，实际 30px」，还原后 8/8 通过
- [x] 2.3 `npx vue-tsc --noEmit` 通过（用例首行加 `// @ts-nocheck`，与本目录 `WorkbenchCrumbs.spec.ts` 同一约定）

## 3. 文档

- [x] 3.1 `doodle-craft` `references/components/layout.md` §3：删除过期的「手写体栈 + 子项 14px」口径，改为令牌族表 + 落点规则
- [x] 3.2 `doodle-craft` `references/tokens.md` §1.5：新增 2026-12-02 侧栏排版令牌化条目，说明声明位置、档位与门禁

## 4. 验收

- [x] 4.1 `cd frontend && node tests/check-style-gates.mjs`：批 1 / 1b / 2 / 3 / 4 全通过，无新增命中
- [x] 4.2 `cd frontend && npx vitest run --project "shared/p0"`：14 文件 / 80 用例通过
- [x] 4.3 `cd frontend && npx vue-tsc --noEmit`：无报错
- [x] 4.4 `git diff` 自审：本变更只涉及 `AppSidebar.style.css`、新增用例、`doodle-craft` 的 `layout.md` / `tokens.md` 与本变更目录；工作区里其它已改动文件属变更前既有状态，未被本变更触碰
- [x] 4.5 `openspec validate sidebar-typography-tokens` 通过（exit 0）。advisory 2 条，都是「需求正文 >500 字符」：侧栏落点表与 L0 字号刻度需求——可验收内容就是这两张映射/档位表，按「一条行为」再拆会打碎契约，故保留并记录
- [x] 4.6 `cd frontend && npx vitest run`：全量用例通过，无既有用例受影响

## 5. 字族尝试与回退（需求方 2026-12-02 两次指令）

- [x] 5.1 先按「侧栏 UI 文本改书写体栈」落地：`tokens.css` 别名区加 `--app-font-hand: var(--font-hand)`，`--sidebar-font-ui` 指向它
- [x] 5.2 需求方当日要求改回鸿蒙：`--sidebar-font-ui` 恢复 `var(--app-font)`，`--app-font-hand` 别名删除（零消费方不留树）
- [x] 5.3 用例字族允许集合定为 `--app-font` / `--app-font-brand` 两支，未来换字体仍是一行
- [x] 5.4 保留 `.logout-btn` 的 `font-family: var(--sidebar-font-ui)`：EP 按钮无 `font-family`，原先走 UA 的 Arial 兜底，与本变更无关地修掉这处不一致
- [x] 5.5 文档回到鸿蒙口径：`layout.md` §3 字族行、`tokens.md` §1.5 字体族场景表、`SKILL.md` 风格段；同时保留 `tokens.md` 里 `public/fonts/lemi/` 的路径勘误
- [x] 5.6 验证：`npx vitest run --project "shared/p0"` 80 用例通过；`node tests/check-font-rules.mjs` 与 `node tests/check-style-gates.mjs` 通过；无头渲染计算样式首族为 `App Sans`

## 6. 一级导航 18px / 500（需求方 2026-12-02 追加）

- [x] 6.1 `tokens.css`：新增字号原子 `--font-size-18: 18px` 与别名 `--app-size-18`（命名沿用 `--font-size-42` 的数字后缀先例），并在 `frontend-l0-design-tokens` 的「字号刻度」需求里登记该档的唯一消费点
- [x] 6.2 `AppSidebar.style.css`：`--sidebar-size-nav` 改指 `--app-size-18`；新增 `--sidebar-size-user` / `--sidebar-size-mark`（各 20）承接原先复用该令牌的底栏账号名与折叠箭头，避免顺带缩小
- [x] 6.3 新增 `--sidebar-weight-nav`（500）与 `--sidebar-weight-nav-active`（600），只作用于一级导航项与标签；`--sidebar-weight-item`（700）保持给徽标、按钮、箭头、账号名
- [x] 6.4 用例：`ROLES` 中一级导航两项改为 18 / 500，折叠箭头与账号名改指新令牌并保持 20 / 700
- [x] 6.5 文档：`tokens.md` §1.4 字号表 + 2026-12-02 18px 档说明 + 侧栏令牌化条目、`SKILL.md` 字号口径与硬规则 2、`layout.md` §3 令牌族表
- [x] 6.6 验证：`node tests/check-style-gates.mjs` 通过；`npx vitest run` 98 文件 / 618 用例通过；无头渲染计算值 18/500（当前项 600）
- [x] 6.7 分组标题（数据 / AI任务 / 运营）字重 600 → 400（`--sidebar-weight-group` → `var(--app-font-weight-regular)`），修正「分组标题比导航项更粗」的反向层级；用例期望值、spec 落点表、`layout.md` / `tokens.md` 同步。按需求方要求本轮不跑测试，仅改值
- [x] 6.8 底栏账号区（admin / 在线 / 退出 / 折叠态退出图标）20·16 / 700·600 → 统一 **16 / 400**：新增 `--sidebar-weight-footer`（400），`--sidebar-size-user` 由 20 改 16，`user-display` / `user-name` / `user-status` / `logout-btn` / `icon-logout` 五个落点改指该字重；用例、spec 落点表、`layout.md` / `tokens.md` 同步。按要求不跑测试

## 7. 沉淀模块文档

- [x] 7.1 新建 `.agents/docs/frontend/sidebar/sidebar_theme_and_typography.md`：令牌族全表、14 落点表、颜色与状态、几何、9 条红线、改法对照、验证命令、变更记录
- [x] 7.2 回到 `frontend/AGENTS.md` 的「模块 → 文档」表登记 `sidebar` 行；`doodle-craft` 的 `references/components/layout.md` §3 加交叉引用
- [x] 7.3 `frontend/AGENTS.md` 的「前端规则」新增 `### 2. 侧边栏设计`，只留一条指路：侧栏样式一律遵循 `sidebar_theme_and_typography.md`。令牌路径、落点表、红线等细节全部留在该文档，索引层不重复描述，因此未新增任何约束条款，不触发根 `AGENTS.md` 第 4 条的变更申请
