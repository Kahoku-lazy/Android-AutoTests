# frontend 索引

> 层级：根 `AGENTS.md` → **本文件** → `.agents/rules/frontend/**`
> 页面、接口和样式以代码为准。这里只留规范和入口。

## 技术规范

1. TypeScript 5.4.5，Vue 3.5.46，Vite 6.4.6，Element Plus 2.14.8
2. 其它：Vue Router、ECharts、axios

## 规则

1. 字体遵循 [`font-assets.md`](../.agents/rules/frontend/theme-assets/font-assets.md)。
2. 改模块前读 [`module-rules/`](../.agents/rules/frontend/module-rules/) 下的同名文件。跨模块改动读两份。没有同名文件，就是没有额外的跨模块边界。页面结构、接口字段和样式看代码。
3. 模块不得覆盖侧栏，见 [`sidebar.md`](../.agents/rules/frontend/module-rules/sidebar.md)。
4. 先出方案、不改代码时，走 [`frontend-change-plan.md`](../.agents/docs/workflow/frontend-change-plan.md)。
