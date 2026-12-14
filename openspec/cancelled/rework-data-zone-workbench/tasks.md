## 1. 令牌与共享件（P0，令牌先行）

- [ ] 1.1 先补令牌再写组件：在 `shared/styles/tokens.css` 新增 `--comp-seg-{gap,pad-x,pad-y,border,radius,shadow,active-workflow,active-case}`、`--comp-footbar-{gap,pad-x,pad-y,border}`、`--comp-console-{line-h,num-ink,mark-err,mark-warn,mark-kw}`；颜色优先复用 `--c-workflow` / `--c-case` / `--ink`，确需新色值先登记 `frontend/tests/token-values.json`；验证 `npm run lint:styles` 通过且输出「令牌层外字面量 0」。
- [ ] 1.2 三个模块令牌文件核对：`tokens/{device-pool,serial-log,knowledge-search}.css` 的选择器必须是各自模块根，模块样式只消费 `var()`、不声明 `--*`、不写颜色字面量；验证 `npm run lint:styles` 的批 6 / 6b 通过（模块声明无真值、无重定义）。
- [ ] 1.3 新增 `frontend/src/shared/components/DoodleSegmented.vue`：手稿 chip 分段件，`tone` 支持 `workflow` / `case`，几何全部来自 `--comp-seg-*` 与现有 `--app-*`，组件 CSS 不出现颜色或尺寸字面量；验证 `frontend/tests/shared/p0/DoodleSegmented.spec.ts` 覆盖 tone 类名、选中态与 `update:modelValue`。
- [ ] 1.4 新增 `frontend/src/shared/components/WorkbenchFootBar.vue`：左文案插槽 + 右操作插槽，内边距与描边来自 `--comp-footbar-*`；验证单测覆盖插槽渲染与空态，`npm run typecheck` 通过。

## 2. 设备管理（P0 + P1）

- [ ] 2.1 `device-pool/index.vue` 把 `.device-toolbar` 与 `.list-controls` 合成一条工具带：左起「在线 / 使用中 / 离线」计数 → `el-select` 状态筛选（保留计数标签）→ 搜索框 → 右侧「共 N 台」；「局域网 / 刷新」移到 `WorkbenchHeader` actions；验证打开 `/devices` 只有一条工具带，筛选与搜索叠加行为与现状一致（现有搜索/筛选用例不改仍通过）。
- [ ] 2.2 「开发调试」开关从工具带移入 `⋯` 下拉，且仅在 `import.meta.env.DEV` 时渲染；验证生产构建（`npm run build` 后预览）看不到该入口，开发态仍能注入模拟设备。
- [ ] 2.3 分页迁到 `WorkbenchFootBar`：文案「第 X / Y 页 · 共 N 台」在左、上一页 / 下一页在右，1 页与 0 台时两键置灰但整条保留；验证 `frontend/tests/device-pool` 相关用例通过并覆盖三种置灰场景。
- [ ] 2.4 每页行数改为视口自适应：用 `ResizeObserver` 量 `.device-table-wrapper` 高度，按 `clamp(floor((h - 54) / 64), 7, 12)` 调 `usePagination.setPageSize`，`tableMinHeightPx` 同步；抽成 `useViewportRows` 单测（720 → 7 行、1080 → 12 行、行数变化回第 1 页）；验证单测 + 两种视口手验。
- [ ] 2.5 `COLUMNS` 给设备列 `fixed: "left"`、操作列 `fixed: "right"`，保留 `useTableDragScroll` 兜底；验证 1024 宽下横向滚动时首列与操作列固定。

## 3. 串口日志（P0 + P1）

- [ ] 3.1 页面骨架收口：去掉 `serial-log-section__head` 只放 Tab 的空壳与多余分隔带，分段 chip 直接贴在工作区上方；页头图标渐变主色、活动 chip、端口列表选中态、`AppTable` accent 全部改为 `--c-workflow`，删除以 `--c-device` 为底的分支，日志区视觉值先进 `--comp-console-*`；验证 `/serial-log` 上不再出现设备绿与紫色主色，`npm run lint:styles` 通过。
- [ ] 3.2 `WifiPortPanel` 改主从布局：左列端口列表（端口 / 来源徽标 / 地址 / SKU / 波特率 / 监听三态 / `size_bytes` 与最近写入），保留「只看监听中」与每页 10 行分页（`usePagination`）；右列日志区随选中端口切换；验证点击端口右侧内容切换、左列仍在，`frontend/tests/serial-log/p0/WifiPortPanel.spec.ts`（新增）覆盖字段与筛选。
- [ ] 3.3 日志区补行号、文本过滤、关键词高亮与复制：在 `helpers/log-port-lines.ts` 新增 `buildLogView(lines, query)` 与 `highlightLogText(text, keywords)` 纯函数（返回片段数组，模板渲染 `<mark>`，不用 `v-html`），`useLogKeywords` 的 `catalog/loaded` 提升为模块级共享；验证 `frontend/tests/serial-log/p0/log-port-lines.spec.ts` 覆盖过滤计数、高亮片段与关闭高亮后纯文本。
- [ ] 3.4 删除 `el-drawer` 日志抽屉与相关状态，更新 `frontend/tests/serial-log/p0/SerialLogPage.spec.ts` 的 stub（`SerialLogTabs` → `DoodleSegmented`）与主从断言；验证该 spec 通过，页面无残留抽屉 DOM 与无用导入。

## 4. 知识库（P0 + P1）

- [ ] 4.1 `knowledge-search/index.vue` 页头补副标题；`ModulePanel` 增加 `managing` 管理模式（仅超管可见「管理」），管理模式才渲染编辑 / 停用 / 预建索引 / 删除与新增入口；新增 `select-all` / `clear` 事件与「已选 n / N」计数，停用模块置灰不可勾选；验证 `frontend/tests/knowledge-search`（新增或补充）覆盖默认只读、管理模式与全选/清空。
- [ ] 4.2 右列配置摘要条：超管挂载时调 `fetchKnowledgeSettings()` 渲染模型 / top_k / 阈值 / 切块 / epoch；非超管不请求该接口，显示「检索配置由超管维护」说明；验证非超管打开页面无 403 请求、无空条。
- [ ] 4.3 命中卡加相似度条（宽度取 `formatScore` 数值）与「复制原文」按钮；验证 `HitCard` 单测覆盖宽度映射与复制内容为 `hit.text`。
- [ ] 4.4 知识库页脚与串口页共用 `WorkbenchFootBar`（左「命中 n 条 / 模块数」，右只读说明）；验证两页底栏高度与内边距一致。

## 5. 清理与令牌

- [ ] 5.1 删除 `SerialLogTabs.vue`、`KsPanelTabs.vue` 与它们的 scoped 样式，确认全仓无引用；收敛设备页 `DevicePoolView.style.css` 里对 `el-button` 的 `!important` 覆写到模块类；验证 `npm run lint:styles` 与 `npm run typecheck` 通过，`rg "SerialLogTabs|KsPanelTabs"` 无结果。
- [ ] 5.2 令牌回流审计（令牌先行的收口）：用 `rg "#[0-9a-fA-F]{3,8}|rgba?\(" frontend/src/modules/{device-pool,serial-log,knowledge-search} frontend/src/shared/components/DoodleSegmented.vue frontend/src/shared/components/WorkbenchFootBar.vue` 与 `rg "^\s*--[a-z-]+\s*:" frontend/src/modules/{device-pool,serial-log,knowledge-search}` 确认无颜色字面量、无模块内令牌声明；验证两条 rg 无命中，且 `npm run lint:styles` 输出「令牌层外字面量 0」。

## 6. 测试与门禁

- [ ] 6.1 更新/新增三页页面级用例：设备（单工具带、底栏分页、行数自适应）、串口（两 Tab、端口→日志切换、只读）、知识库（管理模式、选择计数、配置摘要角色差异）；验证 `npm test -- --run tests/device-pool tests/serial-log tests/knowledge-search` 全部通过。
- [ ] 6.2 全量前端门禁：`npm run typecheck`、`npm run lint`、`npm run lint:styles`（确认批 4/5/6 全部通过、令牌层外字面量 0）、`npm run build` 全部通过；`openspec validate rework-data-zone-workbench` 通过。
- [ ] 6.3 人工验收三页：1440×900 与 1440×720 各过一遍（单工具带、底栏分页、串口主从切换、知识库管理模式、模块色 accent），并确认 `.agents/docs/glossary` 无需同步（页面名与模块归属未变）。
