## 1. 规格与门禁前置

- [x] 1.1 跑一次基线：`cd frontend && npm run lint:styles && npm run lint:lines && npm run typecheck`，把三项结果贴进 PR 说明（本变更全程以这三项为回归基线）
- [x] 1.2 实测 `AppTable` 在 `table-layout="fixed"` 下多列 `minWidth` 的分摊行为：临时在 `/ops/users` 把账号列 `minWidth` 改 300、注册/最后登录改 `minWidth: 170`，量 1440px 下五个非固定列的实际像素与"账号列右侧空白"宽度；不达标则改用「账号列固定 300px」兜底并记录结论（验证：截图 + 控制台取 `getBoundingClientRect`）

## 2. 白底（页面 + 表纸）

- [x] 2.1 在 `modules/ops-console/index.style.css` 给 `.ops-workbench` 覆盖 `--paper` / `--app-bg-card` / `--app-bg-subtle` 为 `var(--color-white)`，照 `ai-assistant/index.vue:198-200` 的写法（验证：`npm run lint:styles` 无新增字面量告警）
- [x] 2.2 给 `.ops-workbench :deep(.sketch-sheet)` 加 `background: var(--color-white)`，保持既有 `box-shadow: none`、不碰描边与圆角（验证：`/ops/users` 与 `/ops/model-configs` 表纸计算底色为白、`box-shadow` 为 `none`）
- [x] 2.3 确认三态不受白底影响：`SkeletonCard`（`--comp-skeleton-*`）、`EmptyState`（无底色）、`ErrorState`（`--app-error-bg`）在两张运营页外观不变（验证：断网触发错误态、清空筛选触发空态各截一张图）

## 3. 手稿键（工具条 / 行内 / 翻页 / 抽屉）

- [x] 3.1 `index.vue`：给只含批量动作的容器加 `sketch-kit`，**不要**加在 `.ops-controls` 整行（会把搜索框一起改成虚线输入）（验证：工具条两键为 1.5px 虚线、无阴影；搜索框几何不变）
- [x] 3.2 行内操作键：`table.style.css` 的 `.ops-action-pill` / `.ops-more` 改为复用 `DoodleBtn`（外层操作格挂 `sketch-kit`），保持「管理 / 编辑 + ⋯」两种形态（验证：`/ops/users` 的「管理」与 `/ops/model-configs` 的「编辑 + ⋯」均为虚线键、静息无影、hover 变黄）
- [x] 3.3 抽屉：`OpsUserDrawer.vue` 的 `.ops-actions` 包一层 `sketch-kit`，三颗键降到 `min-height 30px` / 16px；**不改** `.el-drawer` 的边框、圆角、背景（验证：抽屉三键为虚线键，抽屉壳与其它页一致）
- [x] 3.4 禁用态可辨识：白底下置灰键用淡虚线 + `--app-text-secondary` 文字（验证：未勾选时两键与可用态可区分，截图对照）

## 4. 翻页图标化 + 页码并组

- [x] 4.1 `index.vue` 的 `.ops-pager`：两个 `DoodleBtn` 改为图标键（`lucide` 的 `chevron-left` / `chevron-right`），加 `aria-label` + `title`，可点区域 34×34；把页码文案 `<span>` 从 `.ops-controls` 左侧移入 `.ops-pager`，与箭头同组 `align-items: center`（验证：首/末页置灰仍占位；键盘 Tab 能聚焦并读出"上一页/下一页"）
- [x] 4.2 同一套改法应用到 `model-configs.vue` 的第二行控制区（验证：两页翻页交互一致，页码文案位置一致）

## 5. 矩形 chip（身份 / 状态 / 模型类型）

- [x] 5.1 `table.style.css` 的 `.ops-identity` / `.ops-state` / `.ops-kind`：`border-width` 1.5px → 2px、`border-radius` → 2px、字号 → 16px、字重 → 400（验证：`npm run lint:styles` 通过；量取计算样式四角圆角均为 2px）
- [x] 5.2 `OpsUserDrawer.vue` 里那套重复声明的 chip 同步改（验证：抽屉内 chip 与表格内 chip 计算样式逐项相等）
- [x] 5.3 `OpsModelIdentityCell.vue` / 模型页类型 chip 同步（验证：两页 chip 几何一致，spec 场景「类型 chip 与用户页 chip 同几何」通过）

## 6. 字号重排（表头 20 / 正文 16 / 次级 16）

- [x] 6.1 `table.style.css`：`th` 字号 16 → 20、字重 → 400、保留居中与 emoji 图标、`white-space: nowrap`；`td` 字号 20 → 16（验证：量取 `th` 20px / `td` 16px，且 `npm run lint:styles` 批 1 通过——无 < 16px）
- [x] 6.2 `OpsUserIdentityCell.vue`：账号名去掉 `--app-font-mono`、字号 20 → 16、字重 → 400；邮箱 16px 保持（验证：账号名计算 `font-family` 与 `body` 同栈，字号 16px）
- [x] 6.3 `table.style.css` 的时间列：主行 20 → 16、副行保持 16（验证：两行同字号，主行靠字色区分）
- [x] 6.4 `index.style.css` 的 `.ops-page-info`：20 → 16，与筛选标签、翻页键同档（验证：控制条三处计算字号均为 16px）
- [x] 6.5 搜索输入：`el-input` 在两张运营页的输入文字为 16px（验证：量取 `.el-input__inner` 计算字号）

## 7. 列宽与列对齐

- [x] 7.1 `constants.ts` 的 `OPS_TABLE_COLUMNS`：按 1.2 的实测结论调整「账号 / 注册 / 最后登录」三列的宽度口径，账号列不再吸收全部余量（验证：1440px 下账号列右侧空白 ≤ 一屏 1/6；`npm run test` 通过）
- [x] 7.2 `OPS_TABLE_COLUMNS` 的操作列 `align` 改为 `center`，与 `headerAlign` 同轴；`OPS_MODEL_COLUMNS` 同改（验证：量取列头与按键中心偏差 ≤ 2px）

## 8. 文档与门禁收口

- [x] 8.1 文档同步：`.agents/skills/doodle-craft` 的「虚线归属」清单补一条「运营后台手稿键」（`references/buttons/card-action-button.md` 或 SKILL.md 中登记），避免后人当成违规改回实线（验证：`python -m run check --only font-rules` 与文档自检通过）
- [x] 8.2 全量门禁：`cd frontend && npm run lint:styles && npm run lint:lines && npm run typecheck && npm run test`，全绿（验证：命令输出贴 PR）
- [x] 8.3 人工验收：按 spec 的 9 个场景逐条在浏览器核对（含 1440px 与 1280px 两个宽度、白底、抽屉、禁用态、图标翻页键盘可达），结果贴 PR
- [ ] 8.4 模型配置页回归：两页共用样式文件，逐项确认模型页的 chip、按键、翻页、输入与表纸（验证：截图对照 + 8.3 的场景清单覆盖模型页）
## 9. 验收修订（首轮验收提出的改动）

- [x] 9.1 表头去掉 emoji 图标（两页都去掉 #header-* 槽），列名不再被挤成省略号（验证：/ops/users 与 /ops/model-configs 六个/五个列名完整显示，ue-tsc 通过）
- [x] 9.2 批量停用 / 批量注销字重压到常规档（选中与未选中都不加粗）（验证：量取按键计算字重为 400）
- [x] 9.3 行内「管理 / 编辑 / ⋯」改为实线键：2px 墨边、直角 2px、16px、常规字重、静息无影；表格容器不再挂 sketch-kit（验证：
pm run lint:lines 通过、量取描边样式为 solid 2px）
- [x] 9.4 状态筛选标签与关键字搜索框改 2px 实线灰白描边 + 3px 直角 + 白底，选中标签升到墨色描边（验证：
pm run lint:styles 通过；目视控制条无虚线）
- [x] 9.5 三份 delta（ops-user-console、ops-model-config）与 design.md（D3 / D8 / D9 / D10）同步本次修订（验证：openspec validate rework-ops-users-visual-baseline 通过）
## 10. 迭代 2 · 模型页版式补口（本会话）

- [x] 10.1 `constants.ts`：新增 `OPS_MODEL_KIND_TABS`（全部 + 四类）；模型列宽 300 / 类型 120 / 密钥 200 / 地址 260 / 操作 112
- [x] 10.2 `model-configs.vue`：控制区改「工具条（新建 + 一句说明）+ 控制条（类型筛选 + 搜索 + 页码/翻页）」，删掉从未渲染的 `subtitle` 参数
- [x] 10.3 类型筛选接入 `FilterTabs`：前端过滤、先于分页、与关键字叠加，切换回第 1 页且不发请求
- [x] 10.4 分页收进 `usePagination`（每页 10 条仍来自 `OPS_MODEL_PAGE_SIZE`），删除越界自动夹回
- [x] 10.5 操作列改两枚图标键（铅笔 / 垃圾桶）：常显不折叠、`aria-label` + `title`、删除保留二次确认，移除 `el-dropdown`
- [x] 10.6 新增 `OpsModelAddressCell.vue`：地址 host + path 两行、`title` 整串；语音合成与向量空值显示「不需要」
- [x] 10.7 `OpsModelIdentityCell.vue`：副行去掉类型、模型名去等宽（16px / 400）
- [x] 10.8 抽屉四段分区（接入 / 模型 / 语音 / 向量）+ 厂商与协议两列 + 底部常驻动作条
- [x] 10.9 空态区分「没有匹配的模型」与「还没有模型配置」
- [x] 10.10 本 change 的 `ops-model-config` delta 同步：副行、控制区、操作列、地址、类型筛选、抽屉分区
- [x] 10.11 门禁：`npm run lint:styles` / `lint:lines` / `typecheck` 全通过；`vitest run tests/ops-console` 35 通过
- [ ] 10.12 人工验收：`/ops/model-configs` 在 1440 与 1280 两个宽度核对两行控制区、图标键、地址两行、抽屉常驻动作条
- [x] 10.13 「新建模型」键改蓝底 + 青色描边 + 灰白硬影（ops-primary 页面作用域覆盖，色值全取 T0 令牌）
## 11. 令牌先行补登记（验收复核）

- [x] 11.1 在 	okens/ops-console.css 登记 --radius-rect / --radius-control / --hairline(-soft,-strong)，替换 5 处圆角字面量与 2 处就地描边计算（验证：lint:styles 批 3「悬空引用 0 / 跨边界 0」、批 4 通过）
- [x] 11.2 复核用户管理模块的令牌合规：颜色 0 字面量、字号全部 --app-size-*、动效与阴影走令牌；残留仅头像 order-radius: 50%（圆形，门禁白名单内）（验证：grep 'border-radius: [0-9]' 只剩 2 处 50%）
- [x] 11.3 控件尺寸令牌化：--size-control(-sm) / --size-icon / --size-search / --space-cell-x(-y)，替换翻页键、图标、搜索框宽、行内键高与单元格内距（验证：lint:styles 批 3「悬空引用 0」、grep '(width|height|padding): [0-9]+px' 只剩 chip 内距与头像）- [x] 10.14 令牌归位：白底/表纸/边框真值移入 `tokens/ops-console.css`（`--app-bg-card` / `--app-bg-subtle` / `--app-table-bg` / `--app-border-light` / `--paper`），删除 `index.style.css` 的页根覆盖块
- [x] 10.15 灰度并档：新增 `--hairline-faint`（14%），表头分隔线改用它；半径令牌收成 `2px` / `3px`
- [x] 10.16 门禁扩展（批 6b）：`modules/**` 重定义令牌变量即失败（存量基线：`ai-assistant` 2 文件各 3 处），探针验证可拦
- [x] 10.17 模型页令牌归位：新增 `--control-primary-*`、`--size-action-icon`、`--stroke-control`；主按钮/行内图标键/头像改用 `--size-stroke-sketch` / `--size-control-sm` / `--size-control`，模型模块 CSS 不再出现颜色与尺寸字面量
- [x] 11.4 控制条统一样式：筛选标签与搜索框同高（--size-control 34px）、选中态改淡蓝（--tint-blue-strong）、搜索框淡蓝底（--tint-blue），均在模块令牌块登记（验证：lint:styles 批 3 悬空 0、批 4/5 通过；量取两者 min-height 均为 34px）
- [x] 11.5 首列账号名改半粗 + 蓝色（--color-blue-53），邮箱副行显式常规字重；ops-user-console delta 同步（验证：lint:styles 通过、openspec validate 通过）
- [x] 11.6 批量停用 / 批量注销移入控制条、紧邻搜索框右侧，改实线键（2px 墨边、`--radius-rect`、16px 常规、静息无影、danger 红字红边）；`ops-user-console` delta 的控制区由「两行」改为「一行控件带」（验证：`vue-tsc` 0、`vitest tests/ops-console` 35 通过、批量键 testid 仍在）
- [x] 11.7 行内「管理」键对齐平台助手卡片动作键的几何与动效：1.5px 淡墨边（`--ops-stroke-mid`）、静息无影、hover 左上位移 `--ops-key-nudge` + `--ops-key-lift` 模块色硬影、active 右下位移撤影、focus-visible outline、reduced-motion 降级（验证：`lint:styles` 批 3/4/5 通过、`vitest tests/ops-console` 35 通过）- [x] 10.18 抽屉重做：白底直角发丝边（`--comp-dialog-*` 模块覆盖）、标题 20/400、字段名 16/400 次级色、分区标题 16/400 三级色、输入 16/400 白底、禁用字段 4% 灰
- [x] 10.19 抽屉底部动作键改实线灰边（3px `--stroke-action` + `--control-neutral-line`），取消白底 / 保存绿色渐变，静息无影
- [x] 11.8 勾选列对齐：表头单元格与勾选单元格改 flex 垂直+水平居中（`th .cell`、`td .cell:has(.ops-check)`），勾选框去掉默认 margin 并 `flex: none`（验证：`lint:styles` 通过、表头勾选框与列名同一水平线）