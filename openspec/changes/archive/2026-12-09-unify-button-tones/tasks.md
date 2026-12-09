## 1. 类池与组件

- [x] 1.1 重写 `.control-key` 为普通 tone（30px、1px 描边、2px 圆角、xs 加粗、hover 上浮阴影），验证：`/dev/controls` 普通键外观与配置键一致
- [x] 1.2 重写 `.control-key--danger` 为红底危险 tone，验证：侧栏退出外观与截图一致
- [x] 1.3 删除 `.control-key--primary` / `--grey` / `--save` 定义，验证：`npm run lint:styles` 通过且全仓无引用
- [x] 1.4 新增 `.control-key--sm`，保留 `--icon` / `--lg`，验证：看板三种尺寸可见
- [x] 1.5 `DoodleBtn.vue` 改为输出 `control-key` 类、tone 只映射普通/危险，删除自身 `<style>`，验证：`npm run typecheck` 通过

## 2. 调用点迁移

- [x] 2.1 全仓把 `control-key--primary` / `--grey` / `--save` 替换为普通 tone，验证：全仓 0 引用，语义复核无破坏性误判
- [x] 2.2 全仓把 `DoodleBtn tone="yellow"` / `"teal"` 替换为普通 tone，验证：全仓 0 引用
- [x] 2.3 `assistant-card__action` 换 `control-key`，删除私有 CSS，验证：AI 助手卡片配置/发布外观与截图一致
- [x] 2.4 `mini-btn` 换 `control-key control-key--sm`，删除私有 CSS，验证：dashboard 按钮不塌陷
- [x] 2.5 `logout-btn` 换 `control-key control-key--danger`，删除私有 CSS，验证：侧栏退出外观与截图一致且 `data-testid` 保留
- [x] 2.6 `error-state__btn` 与 `ConfirmButton` 的 el-button 换普通/危险 tone，验证：空态与确认弹窗行为不变
- [x] 2.7 剩余 `el-button`（NotFound、LoginCard、RegisterCard、ProjectList）迁移，验证：表单提交与跳转正常

## 3. 看板与治理

- [x] 3.1 `/dev/controls` 只展示普通/危险两种 tone + 图标 + 三种尺寸，验证：看板截图
- [x] 3.2 更新 `controls.manifest.json` 的 `control-key` 变体与 `replaces`，验证：`npm run lint:styles` 批 7 通过
- [x] 3.3 更新 `shared/components/controls/README.md` 与 `.agents/docs/glossary/frontend.md`，验证：文档描述与代码一致

## 4. 验收

- [x] 4.1 `npx vue-tsc --noEmit`、`npm run lint:styles`、`npm run check:unused` 全绿
- [x] 4.2 `npm test` 694 条全过
- [x] 4.3 `npm run build` 通过，产物无 `/dev/controls`
- [ ] 4.4 受影响页面 1440/1280 截图对照：AI 助手、侧栏、bugs、reports、devices、tasks、ops、登录页（需登录态，留人工验收）
