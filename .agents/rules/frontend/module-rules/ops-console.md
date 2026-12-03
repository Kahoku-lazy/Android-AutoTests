# ops-console

改这个模块时会碰到别的模块，代码里看不出的边界：

- `/ops/users` 与 `/ops/model-configs` 都挂 `requiresOperator`。非运营不进；深链由 `router.ts` 拦回 `/dashboard`。侧栏是否渲染看 `sidebarNavConfig.ts` 的 `requiresOperator`，不在页面里另判。
- 身份只读 `useAuthUser` 的 `isOperator` / `isSuperuser`。不写 `username === "admin"` 这类判断。页面上的置灰不是权限本身，服务端 403 才是。
- 批量注销只有超管能看见和调用。不给运营入口，也不做跨页全选。
- 一次性密码只在抽屉里显示，关闭即清空。不写进日志、`localStorage` 或 URL。
