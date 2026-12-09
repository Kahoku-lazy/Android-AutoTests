# 前端样式与字体

| 门禁 | 查什么 | 范围 | 结果 |
|---|---|---|---|
| style-gates | 下面十批 | `frontend/src` | 阻塞，CI frontend |
| dashed-whitelist | 白名单外不得出现 `dashed` | `frontend/src` 的 `.vue` / `.css` | 阻塞，CI frontend |
| overlay-usage | `ElMessageBox` 只在 `patterns/confirm.ts`；`<el-dialog>` / `<el-drawer>` 只在四个模板组件；`style.css` 保留 `.el-message-box` 皮肤 | `frontend/src` | 阻塞，CI frontend |
| float-usage | 无原生 `title`（`iframe` 例外）、无 `:global(.el-popper`、`<el-tooltip>` 只在 `AppTooltip.vue` | `frontend/src` | 阻塞，CI frontend |
| font-rules | 字体名、字体文件、`@font-face` | `frontend/src` 与字体落点 | 阻塞；CI 不点名 |
| check-fonts | 三档鸿蒙字体文件在，且大小正常 | `public/fonts/harmonyos-sans/` | 不在 34 条里 |

### 弹层选型

| 需求 | 模板 | 宽度 | 模块只写 |
|---|---|---|---|
| 要填表（单列 ≤ 6 字段） | `FormDialog size="narrow"` | 520 | 标题、字段、提交文案 |
| 要填表（多区块） | `FormDialog size="wide"` | 960 | 同上 |
| 只读告知 / 历史 / 预览 | `NoticeDialog` | 440 | 标题、正文 |
| 要/不要的决定 | `confirmDecision` / `confirmInput` | 440 | 正文、动作词 |
| 带结构化正文的确认 | `ConfirmDialog` | 440 | 正文 |
| 详情 / 逐行编辑 | `DetailDrawer` | 520 / 760 | 标题、内容、底部动作 |

两条边界：**模块不得直接写 `<el-dialog>` / `<el-drawer>` / `<el-tooltip>`**；**模块只提供标题、正文、字段与按钮文案，外壳、宽度、圆角、遮罩与关闭策略归平台**（`shared/styles` 的令牌 + `src/style.css` 的皮肤 + `shared/components/patterns/` 的模板）。

### 浮层层级

| 层 | 浮层 | 谁能出现 |
|---|---|---|
| 阻塞层 | `el-dialog` / `el-drawer` / `ElMessageBox` | 只经六个模板壳与 `confirm.ts` |
| 非阻塞层 | tooltip / popover / dropdown / select 下拉 / toast | tooltip 只经 `AppTooltip`；popper 皮肤只在 `style.css`；toast 走 `ElMessage` 既有纸面 |

非阻塞层 MUST NOT 加遮罩、MUST NOT 锁焦点、MUST NOT 承载决策与表单。

### 关闭契约

阻塞层的四条关闭路径 MUST 走模板的同一个入口 `requestClose(reason)`，`reason` 只允许 `action` / `dismiss` / `programmatic` / `route`（`overlay-close.ts` 的 `OverlayCloseReason`）。模块 MUST NOT 自己写 `emit("update:modelValue", false)` 绕过入口，`before-close` 返回 `false` 时必须保持打开。

| 模板 | 按钮 | ESC | 遮罩 | 程序化 / 路由 |
|---|---|---|---|---|
| `FormDialog` | 允许 → `action` | 允许 → `dismiss` | 拦截（`close-on-click-modal=false`） | 允许 → `programmatic` / `route` |
| `NoticeDialog` | 允许 → `action` | 允许 → `dismiss` | 允许 → `dismiss` | 允许 |
| `ConfirmDialog` | 允许 → `action` | 允许 → `dismiss` | 拦截（决策不可误触） | 允许 |
| `DetailDrawer` | 允许 → `action` | 允许 → `dismiss` | 只读态允许，编辑态拦截 | 允许 |
| `ConfirmButton` | 允许 → `action` | 不涉及 | 不涉及 | 允许 |
| `confirmDecision` / `confirmInput` | 允许 → `action` | 允许 → `dismiss` | 允许 → `dismiss` | 允许 |

关闭后 MUST 释放三样东西：焦点回到触发元素、滚动锁解除、遮罩与 teleport 节点从 DOM 移除。DEV 下 `overlay-guard` 会就「同时打开的阻塞层 > 1」「关闭后 400ms 未注销」「路由变化后仍有阻塞层」「关闭原因缺失」四类情况打 `[overlay-guard]` 告警；数量类回归由 `overlay-baseline` 门禁兜底。

`style-gates` 由 `npm run lint:styles` 跑，十一批都要过：

1. `font-size` 不低于 14px（`--app-size-14` 是最小档）。`.vue`、`.css`、`.ts`、`.js` 都查。
2. `visual-materials.css` 的颜色原子唯一，名字命中六段公式（`--color-<色相>-<L>-s<S>[-a<alpha>]-<功能>-ui`），非颜色声明不写纯色；`tokens.css` 不允许再声明颜色原子。
3. 令牌引用能解析到声明，不跨边界借用；令牌层外的裸色字面量直接失败（原为提示）。
4. 阴影模糊半径为 0；圆角和动效时长取已登记的值。
5. 色值只写在 `shared/styles/visual-materials.css`，且登记在 `frontend/tests/token-values.json`；素材库只放数据，不放 `--app-*` / `--comp-*` / 模块用途名。
6. 模块令牌文件的选择器覆盖该模块路由页；`modules/**` 的声明不持色值或 px 真值；模块令牌只声明与平台取值不同的参数，同值重复声明由批 6c 直接判失败。
7. 软口径字面量基线：间距、尺寸、行高、字距、描边宽度、z-index 按文件计数，只降不增；基线在 `frontend/tests/style-literal-baseline.json`，用 `node tests/check-style-gates.mjs --update-baseline` 重写（不带 `--force` 时拒绝抬高基线，确需放宽才加 `--force`），基线缺失即失败。含 `var()` 的混合值会先剥离 `var(...)` 再统计剩余 px/em；`margin: 0 auto`、`inset: 0` 这类全零简写放行。
8. 非令牌层（`shared/styles/cards.css`、`sketched-kit.css`、`motion.css`、组件 `<style>` 等）的自定义属性不得携带颜色或 px 真值（`0px` 除外），只允许 `var()` / `calc()` / `color-mix()` 派生式；批 9 用多行感知的 `scanDeclarations` 扫描，注释不参与判定。
9. `.ts` / `.js` 与 `.vue` 的 `<script>` 中的色值只允许出现在 3 个图表色表（`chartTheme.ts`、`bugDistribution.ts`、`task-stats.ts`）与沙箱文档外壳 `shared/helpers/report-html.ts`。
10. 批 6d：`tokens.css`、`tokens/*.css` 与 `style.css` 不得出现 `#hex` / `rgb()` / 裸 px（`0px` 与 `@media` 断点除外），只允许 `var()` / `calc()` / `color-mix()`；原始数据只能落在素材库。尺寸属性（宽/高/min/max/flex-basis）的 px 值 MUST 用 `var(--px-*)`。

批 8 的边界：只覆盖声明级值，不覆盖 `transform: translateY(6px)` 这类函数内值；尺寸已收口到 `--px-*`（基线 size = 0），剩余 63 处为间距、焦点偏移、层级与两处展示行高。结构性尺寸（纯 `%` / `vh` / `vw` / `fr`，以及只由这些单位与 `var()` 组成的 `calc()`）不计入基线。

素材库的标量按值命名（`--px-16` / `--rem-86` / `--deg-135` / `--pct-38` / `--lh-1-25` / `--ms-150` / `--z-60` / `--font-weight-700`），**改值必须改名**；字距与缓动保留档位名（带符号/不可数值化）。组合值（不对称圆角、阴影、渐变）只在 `tokens.css` 由原子拼出，不新增原子。

门禁自测：`npm run test:styles:selftest` 覆盖混合值、全零简写、注释、多行自定义属性、基线只降不增五类反例，改门禁后必须跑。

不在令牌范围：`.ts` 运行时常量（表格 54/64/980、动画 450/600/350ms）与 chart option 的 `animationDuration`；它们是 JS 计算参数，不能直接消费 CSS 变量，按各模块常量维护，不纳入 6d/8。

画布字号（`fontSize:`）单独计数，只许减少，不许新增。

`dashed` 现有 7 个白名单文件：

```text
modules/ai-assistant/components/AssistantCard.vue
modules/ai-assistant/components/AssistantLanePanel.vue
modules/ai-assistant/components/ThreadLogPanel.vue
modules/dashboard/DashboardView.style.css
modules/dashboard/components/ModelLineChart.vue
shared/components/SectionDivider.vue
shared/styles/sketched-kit.css
```

存量基线是空表。白名单外出现一次就失败。

`font-rules` 全量检查四件事：

- 字体名只允许出现在 `public/fonts/fonts.css`、`src/shared/styles/tokens.css`、`src/shared/helpers/chartFont.ts`。
- `@font-face` 只允许写在 `fonts.css`。
- `.woff2`、`.woff`、`.ttf`、`.otf` 只允许放在 `public/fonts/`。
- `fonts.css` 引用的文件必须存在。

它会失败，但 CI 的 `--only` 没有它。`npm run dev` 和 `npm run build` 的前置会跑同一脚本。`npm run hooks:install` 写入的 pre-commit 只查暂存 diff；钩子不是默认安装的，没装就不算在跑。

`check-fonts` 只确认 Regular、Semibold、Bold 三个 `HarmonyOS_SansSC_*.woff2` 存在，且每档在 1–6 MB。它挂在 `predev` / `prebuild`，失败即中止，不进 `python -m run check`。
