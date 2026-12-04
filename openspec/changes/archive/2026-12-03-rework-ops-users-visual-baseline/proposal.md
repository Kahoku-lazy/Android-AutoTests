## Why

运营后台上一次视觉定稿（`2026-11-17-ops-users-controls-tune` / `ops-table-align-device`）之后，平台主字体已换成鸿蒙、类型刻度收敛为 16 / 20 / 24 三档、并新增了手稿控件皮肤 `sketch-kit`。运营两页仍停留在旧口径上：暖纸底、实边硬影按键、圆角 chip、表头 16 / 正文 20 的字重与层级方向与全站现状相左，标题压不住正文、列宽把「账号」撑出大片空白。

需求方已在原型上逐项确认改版方向（`temps/ops-users-proto.html`），本变更把该原型落成可验收的行为规格。

## What Changes

- **BREAKING**（视觉契约）：`/ops/users` 表头 16 → **20px**、正文 20 → **16px**，表头与正文的层级方向翻转；平台其余表格保持 16px 不变，本页作为**已登记的表头字号例外**。
- **BREAKING**（视觉契约）：身份 / 状态 / 模型类型 chip 由「1.5px 墨边 + 4px 8px 圆角 + 16px 粗字」改为「**2px 墨边 + 2px 直角 + 16px 常规**」。
- **BREAKING**（视觉契约）：按键由实边硬影（`DoodleBtn` 2.5px 实边 + 3px 硬影）改为**手稿虚线键**（1.5px 虚线、radius 3px、静息无影、hover 黄底），覆盖工具条、行内「管理 / 编辑」、翻页与抽屉动作键；**翻页只留图标**（`chevron-left/right`，文案由 `aria-label` + `title` 承载），页码文案并入翻页组、与箭头同轴。
- 运营两页改为**白色纸面 + 白色表纸**（模块作用域覆盖，不动全局纸色），表纸仍为无影变体。
- 账号名**不再使用等宽字体**，与正文同为鸿蒙 16px；邮箱与绝对时间同为 16px，靠字色与字重分层。
- 控制区：页码文案、筛选标签、翻页键、搜索输入统一 **16px**（原搜索输入 20px 下调）。
- 列宽改为**按比例分摊**，账号列不再吸收全部余量（消除宽屏下的大段空白）。
- 操作列单元格对齐改为**居中**，与列头同轴。
- 登记：`frontend-l4-data-surface` 增加「表头字号允许按页登记例外」与「分页控件文案可由 `aria-label` 承载」两条口径。

## 关联文档

无 PRD 编号。需求入口为 2026-12-03 会话结论；可审阅产物为原型 `temps/ops-users-proto.html`，冲突与依据见 `temps/ops-users-plan-conflict-audit.md`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `ops-user-console`: 「用户列表的表纸、字号与首列身份单元」要求被重写 —— 表纸变白、字号三档重排（表头 20 / 正文 16 / 次级 16）、账号名去等宽、chip 边宽与字重、操作键形态与对齐、控制区字号与翻页形态；新增「页面白纸底」要求。
- `ops-model-config`: 与用户页共用样式文件，同步 chip 边宽与字重、「编辑 / ⋯」按键形态、翻页图标化、搜索输入字号、页面与表纸白底。
- `frontend-l4-data-surface`: 表头字号由「全局唯一 16px、禁止模块覆写」改为「未登记页 16px + 登记页例外」；分页控件文案允许由 `aria-label` 承载、视觉为图标键。

## Impact

- 前端页面：`frontend/src/modules/ops-console/`（`index.vue`、`index.style.css`、`table.style.css`、`model-configs.vue`、`components/OpsUserDrawer.vue`、`components/OpsUserIdentityCell.vue`、`constants.ts`）
- 前端令牌：`frontend/src/shared/styles/tokens/ops-console.css`（白底覆盖沿用 `ai-assistant` 的 `var(--color-white)` 写法）
- 共享件：复用 `shared/styles/sketched-kit.css`，**不修改** `DoodleBtn` / `FilterTabs` / `AppTable` / `workbench-theme.css` / `tokens.css`
- 门禁：`npm run lint:styles`（字号 16 下限、圆角与动效白名单）、`npm run lint:lines`（虚线白名单，走 `sketch-kit` 不新增文件）、`npm run typecheck`、`npm run test`
- 不涉及后端接口、权限判定、路由与数据结构
- 文档：`doodle-craft` 技能的「虚线归属」新增本页载体一处；`ops-user-console` / `ops-model-config` / `frontend-l4-data-surface` 三份 spec
