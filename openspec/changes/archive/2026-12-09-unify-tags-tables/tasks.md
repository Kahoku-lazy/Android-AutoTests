## 1. P0 · ControlChip 两种形态

- [x] 1.1 `ControlChip` 增加 `variant` / 新 tone 集合，生成 `control-chip--type|status` 与 tone 类，验证：`npm run typecheck` 通过
- [x] 1.2 `controls.css` 重写 chip：type 方角/1px/7% 底，status 胶囊/1px/13% 底；3+4 色映射到现有 token，验证：`npm run lint:styles` 通过
- [x] 1.3 现有 `ControlChip` 调用点显式补 `variant` 与 tone（bug/device/ops/report/task/evals），验证：全仓无缺省歧义
- [x] 1.4 更新 `ControlChip` 单测覆盖 2 形态、7 槽位、dot 仅 status，验证：`npm test` 通过
- [x] 1.5 看板改为 2 形态 × 3/4 色，验证：`/dev/controls` 截图

## 2. P1 · 状态标签迁移

- [x] 2.1 `assistant-card__chip` / `sop-card__chip` 换 `ControlChip variant="status" tone="warning"`，删除私有 CSS
- [x] 2.2 `badge` / `badge-exec` / `badge-process` / `badge-locked` / `dev-id__badge` 换 status，删除私有 CSS
- [x] 2.3 `report-status`、`ops-state`、`task-status` 复核为 status，旧类删除
- [x] 2.4 `eval-chip` 复核为 status/type 并删除
- [x] 2.5 全仓搜索确认状态类 0 私有，验证：`check-unused-styles` 通过

## 3. P2 · 类型标签迁移

- [x] 3.1 `conn-chip`、`lk-scope-tag`、`rv-badge` 换 type 并删除私有 CSS；`lp-badge` 确认为图标徽标，保留为身份图标
- [x] 3.2 `case-chip` 全部变体换 type（P0/P1 琥珀、P2 墨、system 蓝、business 琥珀），删除私有 CSS
- [x] 3.3 `creator-tag`、`timeline-item__tag` 换 type；`sidebar-menu__badge` 为导航角标、`bug-id__badge` 为图标徽标，保留为身份图标
- [x] 3.4 `act-pill` 改 `control-key--sm`，删除私有 CSS

## 4. P3 · 非标签原子

- [x] 4.1 新增 `atoms/AttachmentChip.vue` 替换 `chat-composer__chip`，验证：删除交互单测
- [x] 4.2 新增 `atoms/SectionTag.vue` 替换 `doc-tag`，验证：4 个 section 标题外观一致
- [x] 4.3 核查 `CountBadge`：`lk-badge` 实为 🔑 图标徽标，不是计数；不新建组件，保留为身份图标并写进 README
- [x] 4.4 新增 `atoms/StatusDot.vue` 替换 `session-status`，验证：可读名与 tooltip 保留

## 5. P4 · 表格单皮肤

- [x] 5.1 `AppTable` 默认 `skin` 改 `flat`，删除 `paper` 分支与样式，验证：14 处 AppTable 编译通过
- [x] 5.2 删除 `table.css` 的 paper 规则与模块表格皮肤，只留 flat 与强调色，验证：`lint:styles` 通过
- [ ] 5.3 7 个列表页 1440/1280 截图对照（需登录态，自动化被 401 拦截，留人工验收）

## 6. P5 · 门禁与验收

- [x] 6.1 `controls.manifest.json` 登记 ControlChip variants/tones，批 7 增加私有标签类禁令
- [x] 6.2 更新 `controls/README.md`、`glossary/frontend.md`、`/dev/controls`
- [x] 6.3 `npx vue-tsc --noEmit`、`npm run lint:styles`、`npm run check:unused` 全绿
- [x] 6.4 `npm test` 全过、`npm run build` 通过
