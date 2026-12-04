## 1. 模式壳

- [x] 1.1 `index.vue` 从 `route.query.mode` 计算模式，切换用 `router.replace` 写回；验证 `/ai-assistant` 默认聊天、`?mode=config` 刷新仍配置。
- [x] 1.2 正文顶部增加模式工具条（聊天/配置），页头不放动作；验证页头只有标题与图标。

## 2. 两种模式

- [x] 2.1 聊天模式复用助手卡，只保留「对话」，不渲染工作流与写操作；验证点击进入既有对话页。
- [x] 2.2 配置模式保留助手区、工作流区、评测/新建入口与编辑弹窗；验证作者与非作者可见性不变。

## 3. 视觉与响应

- [x] 3.1 页面根覆盖白纸底，卡片/页头沿用现有墨线与阴影；验证其它模块底色不变。
- [x] 3.2 助手卡网格与工作流区在宽/窄视口下自适应，不出现横向溢出。

## 4. 门禁

- [x] 4.1 `npm run typecheck`、`npm run lint`、`npm run lint:styles` 通过。
- [x] 4.2 `npm test -- --run tests/ai-assistant`（或等价命令）通过；新增/更新页面级用例覆盖默认模式与配置模式。
- [x] 4.3 `npm run build` 通过；`openspec validate add-assistant-workbench-shell` 通过。
