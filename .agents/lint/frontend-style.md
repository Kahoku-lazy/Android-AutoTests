# 前端样式与字体

| 门禁 | 查什么 | 范围 | 结果 |
|---|---|---|---|
| style-gates | 下面六批 | `frontend/src` | 阻塞，CI frontend |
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

`style-gates` 由 `npm run lint:styles` 跑，六批都要过：

1. `font-size` 不低于 14px（`--app-size-14` 是最小档）。`.vue`、`.css`、`.ts`、`.js` 都查。
2. `tokens.css` 的颜色原子唯一，名字在调色板内，非颜色声明不写纯色。
3. 令牌引用能解析到声明，不跨边界借用。
4. 阴影模糊半径为 0；圆角和动效时长取已登记的值。
5. 色值只写在 `shared/styles/tokens.css` 或 `tokens/*.css`，且登记在 `frontend/tests/token-values.json`。
6. 模块令牌文件的选择器覆盖该模块路由页；`modules/**` 的声明不持色值或 px 真值。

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
