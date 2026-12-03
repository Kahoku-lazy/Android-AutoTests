# sidebar

改侧栏时会碰到别的模块，代码里看不出的边界：

- 侧栏是 L1。`modules/**` 与 `views/**` 不写 `.sidebar*` 选择器，也不覆盖侧栏样式。
- 导航入口、分组、图标、入口配色只有 `sidebarNavConfig.ts` 一个来源。同一分组内的入口不得同色。
- `--sidebar-*` 只在 `.sidebar` 内声明。不提升到 `:root`，不写进 `tokens.css`。
- 新增文本落点先改 `frontend/tests/shared/p0/sidebarTypography.spec.ts` 的 `ROLES`，再写样式。漏登记会被 P0 拦住。
- 改路由、鉴权、折叠、拖拽调宽、退出确认，不属于侧栏样式变更。
