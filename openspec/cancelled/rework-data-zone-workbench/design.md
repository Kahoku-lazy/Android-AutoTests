## Context

三页都在 `wb-shell` 里、各自持有页面根类，样式集中在模块私有 CSS 与 `tokens/{module}.css`。设备页已有 `AppTable`（SketchTable 视觉）与 `usePagination`；串口页的端口表与日志抽屉都写在 `WifiPortPanel` 内，关键词表在 `LogKeywordPanel`；知识库左卡在 `ModulePanel`，右列两张卡在 `QuestionPanel` / `EvalPanel`。`/knowledge-search/settings/` 仅超管可读，`KnowledgeModuleRow` 没有文档数 / 切块数字段。共享件里没有分段 chip 与底栏条，`SerialLogTabs` 与 `KsPanelTabs` 是两份同款手写实现。约束见 proposal 与 specs，这里只写实现取舍。

## Goals / Non-Goals

**Goals:**

- 三页落到同一四段式骨架，且串口 / 知识库的「左列常驻 + 右列工作区」不退化成路由层级。
- 用一件共享分段 chip 与一件共享底栏承载三页的一致控件，同时保住各页模块色。
- 设备行数随视口在 7–12 行间稳定自适应，不闪、不跳页。
- 串口日志从「抽屉里看」变成「一屏里看」，并补上行号 / 过滤 / 关键词高亮 / 复制。

**Non-Goals:**

- 设备详情侧栏、知识库评测左右分栏（P2 后续单）。
- 知识库模块卡显示文档数 / 切块数（需后端字段）。
- 不改 `AppTable` / `AppCard` / `WorkbenchHeader` 对其它模块的默认外观，不新增模块色令牌。

## 令牌先行（硬约束，先于组件实现）

本变更的所有视觉值 MUST 先成为令牌、再被消费，顺序不可倒置——先写组件再回头补令牌视同未做。落点与门禁如下：

| 值类型 | 落点 | 消费方式 | 机械门禁 |
| --- | --- | --- | --- |
| 颜色 | `shared/styles/tokens.css`（共享件用 `--comp-*`）或 `tokens/{module}.css`（模块根作用域） | 只写 `var()` | 批 5：令牌层外字面量必须为 0；新色值先登记 `frontend/tests/token-values.json` |
| 间距 / 尺寸 / 描边 / 圆角 / 阴影 / 动效 | 先用现有 `--app-space-*`、`--app-size-*`、`--app-radius-*`、`--app-shadow-*`、`--app-duration-*`；缺了才新增 `--comp-*` | 只写 `var()` | 批 4：圆角与动效不得裸值，阴影模糊半径必须为 0 |
| 模块样式 | `modules/**` 只消费，MUST NOT 声明任何 `--*` 变量 | 只写 `var()` | 批 6 / 6b：模块声明不得持真值、不得重定义令牌（基线仅 ai-assistant 两处） |

命名与预算：共享件用 `--comp-<component>-<property>`，模块级用 `--comp-<module>-<property>`，值只在 token 文件写一次。本变更预计新增：

- `--comp-seg-{gap,pad-x,pad-y,border,radius,shadow,active-workflow,active-case}`
- `--comp-footbar-{gap,pad-x,pad-y,border}`
- `--comp-console-{line-h,num-ink,mark-err,mark-warn,mark-kw}`

其中颜色项（`active-*`、`num-ink`、`mark-*`）必须逐个登记 `token-values.json`；能复用 `--c-workflow` / `--c-case` / `--ink` 的不新造颜色。

## Decisions

### 1. 骨架在模块内落地，只抽「底栏条」与「分段 chip」两个共享件

页面根、页头、滚动策略保持 `frontend-l2-page-region` 现状；工具带因三页字段差异大（设备是计数 + 下拉 + 搜索，串口是监听筛选，知识库是配置摘要），不抽成同一个组件，只统一版式与顺序。真正重复且值得抽的是：

- `WorkbenchFootBar`：左侧插槽（文案，如「第 X / Y 页 · 共 N 台」）+ 右侧插槽（翻页或只读说明），三页共用。
- `DoodleSegmented`：手稿 chip 分段件，`tone` 取 `workflow` / `case`，替换 `SerialLogTabs` 与 `KsPanelTabs`；几何固定（白底、墨边、位移硬影，具体数值来自 `--comp-seg-*`），只有选中底色随 tone。

备选：把工具带也抽成 `ZoneToolbar`——三页字段差异会让它退化成插槽套插槽，放弃。

### 2. 设备行数自适应：ResizeObserver 驱动 `usePagination.setPageSize`

行数不按窗口高度硬算，而是量表格容器：`rows = clamp(floor((wrapH - 54) / 64), 7, 12)`，容器尺寸用 `ResizeObserver` 监听、`requestAnimationFrame` 去抖；行数变化调用 `setPageSize(next)`（该函数自带回到第 1 页）。`tableMinHeightPx` 同步按新行数计算，避免容器先缩后扩导致抖动。初始值先按视口估算一次，首帧不出现 7 行再跳 12 行。

备选：`window.resize` + 固定断点（<900 → 7 行，≥900 → 12 行）——断点式会留半行空白，且不随工具带高度变化，放弃。

### 3. 串口日志：主从台留在 `WifiPortPanel` 内，选中端口是唯一状态源

去掉 `el-drawer`，把 `activePort` 从「打开抽屉」改为「左列选中项」；左列用 `AppTable` 之外的行式列表（端口 / 来源 / 地址 / SKU / 波特率 / 监听态 / 大小与最近写入），保留「只看监听中」与每页 10 行分页（`usePagination`）。右列日志区沿用 `useLogPorts` 的 `lines / tail / autoRefresh / refreshLines`，新增：

- 行号与过滤：纯函数 `buildLogView(lines, query)` 放 `helpers/log-port-lines.ts`，返回 `{ lines, matched, total }`，便于单测。
- 关键词高亮：`highlightLogText(text, keywords)` 同样放 helpers，按关键词目录做不区分大小写替换，返回片段数组而不是 HTML 字符串，模板里用 `<mark>` 渲染，避免 `v-html`。
- 关键词目录共享：`useLogKeywords` 的 `catalog` 与 `loaded` 提升为模块级状态，两个面板共用一次请求；关键词 CRUD 后仍走 `load()` 刷新。

备选：保留抽屉只补能力（方案 A）——上下文丢失问题不解，且与「主从」口径冲突，放弃。

### 4. 知识库：管理模式是组件内状态，配置摘要只对超管请求

`ModulePanel` 增加 `managing` 本地 ref（默认 false），「管理」按钮仅超管可见；进入管理态才渲染编辑 / 停用 / 预建索引 / 删除与「新增模块」。选择态仍由页面持有（`selected`），新增 `select-all` / `clear` 两个 emit，页面只勾选 `enabled` 的模块；停用模块行点击给出可读提示且不改变选择。

右列配置摘要条：超管挂载时调 `fetchKnowledgeSettings()` 渲染模型 / top_k / 阈值 / 切块 / epoch；非超管不请求该接口，改为一行「检索配置由超管维护」的说明，避免 403 噪音。命中卡加相似度条（宽度 = `formatScore` 数值），复制按钮只复制 `hit.text`。

备选：配置摘要对所有人展示静态值——会误导非超管以为可改，放弃。

### 5. 设备页：工具带合并、开发调试进「更多」、固定列

`device-toolbar` 与 `list-controls` 合成一条 `.device-toolrow`：左起「在线 / 使用中 / 离线」计数 → 状态下拉（`el-select`，保留 spec 口径）→ 搜索 → 右侧「共 N 台」；「局域网 / 刷新」上移到页头 actions；「开发调试」收进 `⋯` 下拉且仅在 `import.meta.env.DEV` 时渲染（与 `main.ts` 的既有判定一致）。分页移到底栏 `WorkbenchFootBar`。

表格加 `fixed: "left"`（设备列）与 `fixed: "right"`（操作列），窄视口先保身份与操作；`useTableDragScroll` 保留作为兜底，不移除。

### 6. 串口页 accent 收敛到 `--c-workflow`

把页面图标渐变主色、端口列表选中态、活动 chip、`AppTable` 的 `accent` 全部改为 `--c-workflow`，并删掉 `WifiPortPanel.style.css` 里以 `--c-device` 为底的分支；同时收敛 `!important` 覆写到模块作用域类（`.sl-*`），不再对 `el-button` 全局覆写。

### 7. 令牌先行落到三处具体收口

按上节顺序执行，不做事后补票：

- 先补齐 `--comp-seg-*`、`--comp-footbar-*`、`--comp-console-*` 并登记色值，再写两个共享件；组件 CSS 里只允许 `var()`。
- 串口页现有以 `--c-device` 为底的 `!important` 分支与紫色图标渐变，改为消费 `--c-workflow`，并通过 `tokens/serial-log.css` 暴露 `--comp-console-*`；模块样式里不再出现颜色字面量与 `--*` 声明。
- 知识库命中分数条与配置摘要只用 `--c-case` / `--app-*` 现有组合，不新增颜色。

## 模块防火墙自检

- 只改 `frontend/src/modules/{device-pool,serial-log,knowledge-search}`、`frontend/src/shared/components`（新增两个共享件）与对应 tokens；不跨模块 import。
- 不改后端接口、权限判定、`api.ts` 契约；知识库配置摘要复用既有 GET，仅按角色决定是否请求。
- 不新增依赖；`AppTable` / `AppCard` / `AppTabs` 的默认外观不改。
- 不改路由、不加详情页；三页仍各只有一条路由记录。

## Risks / Trade-offs

- [行数自适应引起布局抖动] → ResizeObserver + rAF 去抖，首帧按视口估算，`tableMinHeightPx` 与行数同步。
- [主从台在窄屏挤压日志宽度] → <1100px 时左列收窄到 260px；<900px 改为上下堆叠（左列在上，仍可见），不做抽屉。
- [关键词高亮在 2000 行上做替换有性能风险] → 只处理当前读取的 tail（默认 500 行，上限 2000），高亮开关关闭时直接跳过替换，纯函数可单测。
- [移除抽屉会让 `SerialLogPage.spec` 的 stub 失效] → 同步把 stub 改为分段 chip 与主从断言（任务里列出）。
- [串口 active chip 由柠黄改青，视觉基线与旧截图不同] → 属预期 BREAKING 视觉变化，验收以 spec 的 `--c-workflow` 为准，其余页面 chip 不动。

## Migration Plan

纯前端改造，无数据迁移。按 P0（共享件 + 骨架 + 颜色）→ P1（行数自适应、主从日志台、知识库摘要与分数条）两批提交，每批独立可回滚；回滚即恢复对应模块文件与样式，不影响后端与数据。

## Open Questions

无。知识库模块规模字段已明确排除；设备详情侧栏与评测分栏列为后续变更。
