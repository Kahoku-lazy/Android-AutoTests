## Why

运营两页（`/ops/users`、`/ops/model-configs`）的列表控制条（搜索框、工具条键、行内键、分页键、抽屉底部键）目前各自在页面样式里写几何：同一套「实线灰边 + 直角」在 4 个 CSS 文件里重复，且与 `DoodleBtn` 的硬边皮肤、`sketch-kit` 的虚线皮肤在同一屏并存。平台列表页的搜索框已有 5 种皮肤、按键已有 6 种皮肤，超过「同类控件 ≤3 种」的口径。

本变更只做第一步：把**列表控制条**抽成共享样式契约（类 + `--comp-control-*` 令牌），先把 ops 模型页迁过去，验证契约可用；其它页面按后续小变更逐个接入。

## What Changes

- 新增共享样式表 `shared/styles/controls.css`，提供 5 个控制类：`.control-search`、`.control-key`、`.control-key--icon`、`.control-key--danger`、`.control-key--primary`（另有 `.control-key--lg` 用于 34px 翻页键、`.control-key--save` 用于抽屉保存）。
- 在 `shared/styles/tokens.css` 新增 `--comp-control-*` 令牌组；消费侧只引用，不写字面量。
- `main.ts` 全局引入该样式表（与 `sketched-kit.css` 同级）。
- `/ops/model-configs` 迁移：搜索框包 `.control-search`、工具条主键、行内编辑/删除、分页键、抽屉底部键改原生 `<button class="control-key …">`；删除 `model-configs.style.css` 里对应的重复几何。
- `/ops/users` 同步迁移：搜索框、批量停用/注销、行内「管理」、翻页键改控制类，并删除 `index.style.css` / `table.style.css` 里的重复几何。

## Impact

- 前端：`shared/styles/controls.css`（新增）、`shared/styles/tokens.css`、`main.ts`、`modules/ops-console/{index.vue,index.style.css,model-configs.vue,model-configs.style.css,table.style.css,components/ModelEditorDrawer.vue}`（模型编辑抽屉拆分为独立组件，满足 Vue 文件 <500 行门禁）。
- 不改：`DoodleBtn` / `FilterTabs` / `AppTable` / `workbench-theme.css`；两页搜索框统一为共享实线皮肤（用户页原蓝色调输入底色一并收敛）。
- 门禁：`lint:styles`（令牌层外字面量、圆角刻度、批 6b）、`lint:lines`、`typecheck`、`vitest tests/ops-console`。
- 规范：新增 capability `frontend-doodle-control-bar`，写清控制条与 `sketch-kit` 的虚实线边界。
