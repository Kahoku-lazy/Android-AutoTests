## 1. 令牌

- [x] 1.1 在 `frontend/src/shared/styles/tokens.css` 的 `:root` 段新增 `--comp-dialog-surface: var(--color-white)`、`--comp-dialog-line: var(--color-blue-82)`、`--comp-dialog-accent: var(--color-blue-53)`、`--comp-dialog-foot: #f7fbff`、`--comp-overlay-shadow: 0 14px 36px rgba(70, 96, 198, 0.16)` 五个令牌；验收：`cd frontend && npm run lint:styles` 通过，五个令牌各声明一次
- [x] 1.2 改 `--comp-dialog-radius` 为 `12px`，`--comp-dialog-bg` 改引用 `--comp-dialog-surface`，`--comp-dialog-border` 改引用 `--comp-dialog-line`，`--comp-dialog-shadow` 改引用 `--comp-overlay-shadow`；`--comp-popper-radius` 改 `8px`、`--comp-popper-shadow` 改引用 `--comp-overlay-shadow`；验收：`npm run lint:styles` 通过，且 `git diff` 里没有新增未经登记的色值字面量
- [x] 1.3 在 `frontend/tests/token-values.json` 登记新增与改值的令牌（含 `#f7fbff`、`0 14px 36px rgba(70, 96, 198, 0.16)`、`12px`、`8px`）；验收：`npm run lint:styles` 批 5 报「令牌值已登记」且数量与文件一致

## 2. 皮肤

- [x] 2.1 `frontend/src/style.css` 的 `.el-dialog` / `.el-drawer` / `.el-message-box` 改取蓝白令牌：面取 `--comp-dialog-surface`、描边取 `--comp-dialog-line`、圆角取 `--comp-dialog-radius`、阴影取 `--comp-overlay-shadow`；验收：任一弹窗计算样式为白底、`#a2d1fe` 描边、12px 圆角、36px 模糊阴影
- [x] 2.2 新增主行动 / 次行动按钮皮肤（`.el-button--primary`、模板内主按钮）取 `--color-blue-53` 与悬停 `--color-blue-42`，白底次按钮取 `--comp-dialog-line` 描边；危险按钮保持 `--comp-btn-danger-*`；验收：弹窗 footer 只有一个蓝色实心按钮，危险确认只有一个红色实心按钮
- [x] 2.3 新增覆盖层内输入框 / 下拉 / 复选五态：默认 `--comp-dialog-line`、聚焦 `--color-blue-68` + 3px `--color-blue-89` 外环、错误 `--color-red-46` + `--color-red-83` 外环、禁用文字 `--app-text-disabled`、控件高度 36px、圆角 8px；验收：聚焦时外环可见且不改变布局宽度
- [x] 2.4 `.el-popper` 与 `.el-message` 对齐同一套面与描边，`.el-select-dropdown` / `.el-dropdown-menu` 背景取 `--comp-popper-bg`，菜单项悬停取 `--color-blue-89`、选中字重 800；验收：tooltip / popover / dropdown / select 四者底色与描边一致，toast 保留语义图标色
- [x] 2.5 弹窗页脚底色改取 `--comp-dialog-foot`，`.el-message-box__btns` 同步；验收：页脚与正文有可见分层但不抢主行动的视觉重量

## 3. 壳

- [x] 3.1 `FormDialog.vue` / `NoticeDialog.vue` / `ConfirmDialog.vue` / `DetailDrawer.vue` 的标题左侧加 8px 圆角色点，默认取 `--comp-dialog-accent`；`ConfirmDialog` 在 `severity="danger"` 时取 `--comp-btn-danger-bg`；模块不传色；验收：四个壳各出现一个色点，且 `<style>` 段内没有色值字面量
- [x] 3.2 六个壳的宽度取色与 `<style>` 段做一次自检：只留布局属性，颜色 / 圆角 / 阴影全部来自令牌；验收：`grep` 四个壳的 `<style>` 无十六进制与 `rgb(`

## 4. 验证

- [x] 4.1 确认模块侧零改动：`git diff --stat frontend/src/modules frontend/src/views` 为空；验收：36 个调用点的文件全部未变
- [x] 4.2 浏览器抽样四类浮层（select 下拉、tooltip、popover、危险确认），读计算样式确认白底 / `#a2d1fe` 描边 / 12px 圆角 / 柔和影 / 蓝主键；截图存 `temps/`；验收：四类取值一致，无 Element Plus 出厂蓝
- [x] 4.3 三条门禁全绿：`npm run lint:styles`、`npm run lint:overlay`、`npm run lint:float`；再加 `npm run typecheck` 与 `npm test`；验收：全部通过，vitest 无新增失败

## 5. 文档

- [x] 5.1 更新 `.agents/lint/frontend-style.md` 的「弹层选型」表，补一列皮肤口径（蓝白清爽：白面 / 蓝线 / 12px / 柔和影）与「页脚只有一个主行动」约束
- [x] 5.2 在 `design.md` 记录「弹层与页面骨架分叉」的处置结论（本单不扩围，后续单独立项），并在归档前复查该风险是否仍然成立
