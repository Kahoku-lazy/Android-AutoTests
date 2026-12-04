## Context

运营两页（`/ops/users`、`/ops/model-configs`）共用 `modules/ops-console/table.style.css` 与 `index.style.css`，表纸与 chip 的几何、按键形态、字号档位全部落在这两个文件里；模块令牌集中在 `shared/styles/tokens/ops-console.css` 的 `.ops-workbench` 作用域。

当前实现与周边事实：

- 页面根：`<div class="doc-page doc-page--fixed wb-shell ops-workbench">`（`index.vue:230`、`model-configs.vue:243`）
- 按键：工具条 / 翻页 / 抽屉动作键统一是 `DoodleBtn`（2.5px 实边 + `3px 3px` 硬影、20px）；行内「管理 / 编辑」是私有 `.ops-action-pill`（2px 实边 + 硬影），`⋯` 是 `.ops-more`
- 表纸：`AppTable` + `accent`，`box-shadow: none`（无影变体已登记），底色取 T0 `--comp-sheet-bg`（暖纸）
- 表头：字号由 `workbench-theme.css` 的单一定义给 16px；`table.style.css` 只覆写居中、内距与背景渐变
- 已有手稿皮肤：`shared/styles/sketched-kit.css` 按 `.sketch-kit` 作用域生效，**已在虚线白名单内**，覆盖 `.doodle-btn` 与 `el-input` 全套状态
- 布局：`AppTable` 的 `normalizeSize()` 明确丢弃以 `%` 结尾的列宽；该页 `table-layout="fixed"`
- 状态三件套（骨架 / 空 / 错）分别取 `--comp-skeleton-*`、无底色、`--app-error-bg`，不依赖 `--app-bg-card`，纸面转白不改变它们

## Goals / Non-Goals

**Goals:**

- 把原型（`temps/ops-users-proto.html`）的版式落成可验收行为：白底、手稿键、矩形 chip、字号重排（表头 20 / 正文 16）、图标翻页、列宽按比例分摊、操作列居中
- 运营两页保持同一套视觉语言（共用样式文件，不允许分裂出两套圆角/边框/阴影）
- 全部改动落在既有规范口径内：不新增虚线载体文件、不新增字号档、不新增全局令牌

**Non-Goals:**

- 不改表头字号的**全局**默认（其余四张表保持 16px）：本变更按「已登记例外页」处理
- 不改分页状态机：`useOpsUsers.ts` 的服务端分页保持原样（详见 Risks 的 D2）
- 不改后端接口、权限判定、路由与数据结构；不动抽屉壳的边框 / 圆角 / 背景（`frontend-l5-overlay` 口径）
- 不引入第五档字重（只用 400 / 600 / 700），不引入新字体

## Decisions

**D1 · 白底写在页面样式，不写模块令牌文件。**
照 `ai-assistant` 的既有做法（`modules/ai-assistant/index.vue:198-200`）：在 `index.style.css` 里对 `.ops-workbench` 覆盖 `--paper` / `--app-bg-card` / `--app-bg-subtle` 为 `var(--color-white)`。备选「改 `tokens/ops-console.css` 的 `--app-bg-card` 并新增 `--comp-sheet-bg`」被否：全仓没有任何模块覆盖 `--comp-*` 的先例，为一个页面开这个口子成本高于收益。
代价：`--app-bg-subtle` 转白后 `sketch-kit` 的置灰键失去凹陷底，故补一条「淡虚线 + 次要色文字」的禁用态断言（已写进 spec）。

**D2 · 表纸白底用直接属性覆盖，不动 `--comp-sheet-bg`。**
`.ops-workbench :deep(.sketch-sheet) { background: var(--color-white) }`，与既有无影变体（`box-shadow: none`）同一层写法，只覆盖背景，不碰描边宽度/颜色/圆角（后者由 `frontend-doodle-sketch-table` 锁死）。

**D3 · 手稿皮肤只用于工具条、翻页与抽屉；行内操作键改实线。**
给**只含按键的容器**挂 `sketch-kit`（`.ops-toolbar`、翻页组、抽屉 `.ops-actions`），复用 `sketched-kit.css`。行内「管理 / 编辑」按验修改为**实线键**（2px 墨边、直角 2px、16px 常规、无影），不再挂 kit——虚线在表格行内与 2px 矩形 chip 抢同一视觉签名。理由：`check-dashed-whitelist.mjs` 的 `OWNERS` 不含 `modules/ops-console/**`，自写 `1.5px dashed` 会让 `npm run lint:lines` 直接红；而复用已登记皮肤零新增、零门禁改动。
注意：`sketch-kit` 同时覆盖 `el-input`（`sketched-kit.css:151`），所以**不能**挂到 `.ops-controls` 整行，否则搜索框会连带变成虚线 16px——与"输入 16px"无关，而是会把输入框几何也改掉，超出本变更范围。

**D4 · 翻页键图标化 + 页码并入同组。**
键内放 `lucide` 的 `chevron-left` / `chevron-right`（项目已在用 lucide），两个键各带 `aria-label` + `title`；`<button>` 的可点区域 34×34。页码文案保留文字「第 X / Y 页 · 共 N 条」，与两个箭头同组、`align-items: center`。
备选「自绘 SVG」被否：项目图标来源已统一到 lucide，没必要另起一套。

**D5 · 列宽改多列 `minWidth` 分摊。**
`AppTable.normalizeSize()` 会丢弃 `%`，所以不能写百分比。做法：账号列 `minWidth: 300`、注册/最后登录改 `minWidth: 170`，让腾出的空间在这三列间分摊；身份/状态/操作保持固定宽度。
风险：该页传了 `table-layout="fixed"`，EP 在 fixed 布局下的分摊行为必须在浏览器实测；若实测不达标，退化为「账号列固定 300px + 新增一列占位」的兜底（兜底方案在 tasks 里留了口子）。

**D6 · 操作列单元格居中。**
`OPS_TABLE_COLUMNS` 里操作列当前 `align: "right"` + `headerAlign: "center"`，导致按钮与列头错轴约 40px；把 `align` 改为 `center` 即可，两页同改。备选「列头也改右对齐」被否：列头右对齐与其它列（居中）不一致。

**D7 · 抽屉只改按钮，不碰壳。**
`OpsUserDrawer.vue` 的 `.ops-actions` 包一层 `sketch-kit`，让三颗 `DoodleBtn` 吃手稿键；`.el-drawer` 的边框/圆角/背景保持 `style.css` 的全局皮肤（`frontend-l5-overlay:107/117`）。

**D8 · 字重只用 400。**
表头、正文、chip、按键统一常规档；不写 500（平台只有 400/600/700，写 500 会静默落到 400，属于写了不存在的值）。需要更强层级时由字号（20 vs 16）与 2px 描边承担。手稿键在 kit 里默认 800，本页统一压到 400（含选中态），否则「批量停用」比列名还重。

**D9 · 表头去掉 emoji 图标。**
20px 列名 + 固定列宽下，图标把「身份 / 状态 / 操作」挤成省略号，列名读不全。验收要求是"标题要显示出来"，故列名成为表头唯一内容，表头只保留居中、常规字重与不折行。

**D10 · 筛选与搜索改粗实线灰白。**
FilterTabs 的出厂 1px 浅边在白纸上看不见，原型里的虚线又与"表格区不使用手稿虚线"的裁决冲突。故两者统一为 2px 实线、color-mix(ink 18~22%) 灰白描边、3px 直角、白底，选中态才升到墨色描边。

**D11 · 圆角与灰白描边补齐令牌（令牌先行）。**
验收时发现 5 处 order-radius: 2px / 3px 字面量与 2 处就地 color-mix(ink ...) 描边：过了门禁（RADIUS_FIGURE 白名单放行 2px/3px）但违反 rontend-l0-design-tokens:307「可见盒子圆角 MUST 取登记令牌」。已在 	okens/ops-console.css 的 .ops-workbench 登记 --radius-rect: 2px、--radius-control: 3px、--hairline / -soft / -strong，消费点全部改 ar()。命名不用 --ops-* 前缀：模块令牌文件里既有「模块私有家族可声明在模块根作用域」，又有「取消模块命名空间、改用同名覆盖」两种表述，取**无前缀的规格名**避开正面冲突。头像的 50% 是圆形而非规格圆角，保留字面量（门禁白名单内）。
## 模块防火墙自检

- 跨 App import：无。本变更只碰 `frontend/`，不新增任何后端依赖。
- 禁止跨 App import service/runner/consumer/state_machine：不涉及。
- INSERT/UPDATE/DELETE 收敛到 `api.py`：不涉及（无写接口变化）。
- 前端不直连数据库：不涉及。
- 结论：设计未引入新的跨模块依赖，防火墙无新增例外。

## Risks / Trade-offs

- **[共用样式文件把改动带到模型配置页]** → 已在 spec 里为 `ops-model-config` 补齐同口径要求，tasks 里单列「模型页回归」一项；若需求方只想改用户页，则表头字号需用页面 modifier 限定，代价是同模块两页字号分裂。
- **[表头 20px 与 `frontend-l4-data-surface` 的"全局唯一"冲突]** → 本变更把它改成「默认 16px + 登记例外页 20px」，并在 spec 里点名两页；不登记就会在评审时被当成违规覆写。
- **[`fixed` 布局下 `minWidth` 分摊行为不确定]** → 浏览器实测为验收前置；不达标走固定宽度兜底。
- **[白底后置灰键对比度下降]** → spec 增加禁用态断言；实现时用 `--app-text-secondary` 文字 + 淡虚线，不依赖底色差。
- **[既有漂移 D1/D2/D3 仍在]** → `ops:365` 页码 16px 与代码 20px 不一致、`usePagination` 规定与 ops 服务端分页不符、BUG/报告页覆写表头字重；三者均为**本变更前已存在**，不在此修，登记在此供评审判断是否需要另开变更。
