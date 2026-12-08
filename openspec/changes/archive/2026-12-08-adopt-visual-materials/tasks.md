## 1. 映射与素材库

- [x] 1.1 用脚本按色值精确匹配生成「87 旧名 → 87 新名」映射，并核对 6 个模块独有颜色与 2 个阴影 alpha 的实测 HSL；验证映射 0 缺失、0 一对多、总数 95
- [x] 1.2 新建 `frontend/src/shared/styles/visual-materials.css`：80 颜色 + 75 `--px-*` + 4 `--rem-*` + 4 `--deg-*` + 2 `--pct-*` + 8 `--lh-*` + 6 `--tracking-*` + 3 `--ms-*` + 2 `--ease-*` + 7 `--z-*` + 5 字重 + 5 字体族，选择器只用 `:root`；验证每条颜色命中六段公式、无 `--app-*`/`--comp-*`/模块前缀
- [x] 1.3 `main.ts` 在 `tokens.css` 之前导入素材库；验证 `npm run build` 通过、控制台无缺变量告警

## 2. `tokens.css` 组合层

- [x] 2.1 删除 87 个旧 `--color-*` 声明，所有引用改新名；验证 `rg "var\\(--color-(?!.*-ui)"` 命中 0
- [x] 2.2 字号/字重/行高/间距/圆角/阴影/时长/层级/描边改为素材库组合（`var(--px-*)` / `var(--lh-*)` / `var(--ms-*)` / `var(--z-*)`）；验证 `tokens.css` 内裸色与裸 px 命中 0（结构性零值除外）
- [x] 2.3 `--comp-*` 中约 60 条含裸 px/色值的声明改为 `var()` 组合，`--app-*` 名字全部不变；验证 `git diff` 中无 `--app-` 改名行

## 3. 消费点迁移

- [x] 3.1 按 1.1 映射替换 `frontend/src/**` 中 358 处 `var(--color-*)`（含 `.ts` 字符串与 `iconGradient`）；验证旧名命中 0、替换值与映射逐条相等
- [x] 3.2 抽查 10 个代表组件（KpiCard / SketchCard / DoodleBtn / AppSidebar / AssistantCard / ChatComposer / DeviceIdentityCell / TaskBoard / ModelLineChart / BugDistributionChart）的解析值未变；验证旧名与新名解析值脚本比对 0 差异

## 4. 模块令牌与侧栏

- [x] 4.1 9 个模块令牌文件 144 条声明改为素材库引用（颜色 `var(--color-*)`、长度 `var(--px-*)`、组合 `color-mix()`）；验证文件内裸色/裸 px 命中 0
- [x] 4.2 6 个模块独有颜色只保留用途别名（`--c-*` / `--comp-*` → `var(--color-...)`）；验证素材库里没有模块前缀、模块文件里没有色值
- [x] 4.3 `tokens/sidebar.css` 41 条改为素材库引用；验证侧栏在 6 页指纹中无差异

## 5. 门禁

- [x] 5.1 批 2 数据源改为素材库：颜色命名按六段公式校验，`PALETTE` 改为「公式 + 80 个原子值」；验证不合规名（如旧 `--color-blue-82`）被拒绝
- [x] 5.2 新增批 6d「素材库之外无原始数据」：`tokens.css` / `tokens/*.css` 出现 `#hex` / `rgb()` / 裸 px（`0px` 除外）即失败；验证临时写回一处裸色/裸 px 时 exit 1
- [x] 5.3 批 5 / 6c 的数据源合并素材库，`token-values.json` 覆盖全部在用颜色（现 80 色，registry 含历史值）；验证在册值全覆盖、无未登记色
- [x] 5.4 `check-font-rules.mjs` 白名单加入素材库；验证字体族只出现在 `fonts.css` / 素材库 / `chartFont.ts`
- [x] 5.5 负向自测：素材库外写 `#fff`、写 `padding: 7px`、写旧颜色名，三处均失败；撤销后 10 批全过

## 6. 文档与验证

- [x] 6.1 更新 `.agents/lint/frontend-style.md`（素材库位置、公式、批 6d、值命名「改值必改名」）与 `frontend/AGENTS.md` §5
- [x] 6.2 `npm run lint:styles`、`npm run typecheck`、`npm test`、`npm run build` 四项全绿
- [x] 6.3 用系统 Edge + 真实后端渲染 5 个受保护页 + 登录页，改前/改后计算样式指纹差异 0、控制台 0 报错；截图存 `temps/shots/materials-*`
- [x] 6.4 `openspec validate adopt-visual-materials` 通过；`python -m run check` 33/33；任务勾选与状态一致
