## Why

需求方要求把**鸿蒙黑体提为平台主字体**。当前实现与规格都把默认字体钉在手写体栈上（`--font-body` 首族 `TaskPilotNaipao` / `TaskPilotChinese`，鸿蒙退为回退链第一位），这条口径是 2026-12-01 当天才切换的。反转之后能解决两个既有问题：

1. **主字体是不可依赖的资产**。鸿蒙三个 TTF 不入库，由 `python -m utils.fetch_fonts --soft` 从华为官网现取，取用失败不阻断构建。它做兜底时无所谓；一旦成为主字体，「字体在不在」就直接决定全站观感，而当前形态下（离线机、内网部署、CI）它可能静默缺失，页面退化成系统黑体且不报错。
2. **平台前端与 AI 执行报告已不是同一支字**。`ae-harness-report-render` 规格要求报告正文首选 `HarmonyOS Sans SC`「与平台 `--font-body` 同一支」，`render.py` 的 `--app-font` 也确实首选鸿蒙；但平台 `--font-body` 已被换成手写体，这句规格承诺名存实亡。鸿蒙回归主位后两者重新同族。

## What Changes

- **BREAKING**（视觉层）：`--font-body` 首族由 `TaskPilotNaipao` 改为 `HarmonyOS Sans SC`，回退链为 `PingFang SC → Noto Sans SC → Microsoft YaHei → system-ui`；手写体不再出现在正文链。
- 手写体退为**装饰位**：新增 `--font-hand`（`TaskPilotNaipao` → `TaskPilotChinese` → 鸿蒙 → 系统栈）承载，仅在 `--font-card-title` 一处消费；`--font-card` 回到 `var(--font-body)`，`--font-card-number` 仍以 `TaskPilotLatin`（Cabin Sketch）打头供卡片大数字。
- 字体资产形态改为**入库 woff2**：三档官方 TTF 转 woff2 后入库（实测 Regular 8.09MB → 4.12MB，另两档同源同比例，合计约 12.3MB，仓库由此增重）；`@font-face` 的 `src` 改 woff2；`.gitignore` 继续忽略 `*.ttf`，`python -m utils.fetch_fonts` 保留为「重新生成 woff2」的来源工具，新增转码与产物校验。
- 构建入口不再自动取字体：`npm run dev` / `npm run build` 的 `predev` / `prebuild` 去掉 `fetch_fonts` 调用，CI 不再需要外网。
- 许可口径同步修订：`public/fonts/harmonyos-sans/README.md` 的合规表第②条由「不转码」改为「**容器格式转换（TTF→woff2），字形与表数据未改动**」，体积表改实测值。这是需求方明确认下的解读：woff2 是 W3C 定义的无损容器，解压后字体表与官方包一致，不构成许可条件②所禁止的「修改字体或其组件」。
- 许可条件①落实：登录页页脚字体声明由「字体 乐米拾光手札体 / 乐米小奶泡体」改为「字体 HarmonyOS Sans SC」。
- 字重口径：`body` 保留 `font-synthesis: weight`。鸿蒙 400 / 600 / 700 走真字重，`--font-weight-heavy`（800）仍由浏览器合成，保留合成声明可避免 800 视觉变轻。
- 不改：字号三档刻度（正文 20 / 标题 24 / 小标签 16）、间距与圆角与阴影与动效、路由、接口、数据；AI 执行报告 HTML 不动（其正文已首选鸿蒙，本次反而消除它与平台的族差）。

## 关联文档

无 PRD 编号：本次是需求方直接指定的视觉口径调整（默认字体反转为鸿蒙 + 字体资产转 woff2 入库），需求入口为 2026-12-01 会话结论；可验收的契约即本变更的规格增量。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `frontend-l0-design-tokens`: 「默认 UI 字体为手写体栈，鸿蒙黑体作回退与兜底」被改写为「默认 UI 字体为鸿蒙黑体，手写体退为装饰位」；「字体二进制不入库，缺失时按需取用且不阻断构建」被改写为「字体二进制以 woff2 入库，原包 TTF 不入库」
- `task-list-module`: 「卡片与列表字体族由平台共享层提供」一节中「两页字体栈均以 `TaskPilotNaipao` / `TaskPilotChinese` 开头」改为以 `HarmonyOS Sans SC` 开头，卡片标题仍取手写体装饰位

## Impact

- 前端代码：`shared/styles/tokens.css`（`--font-body` / 新增 `--font-hand` / `--font-card*`）、`public/fonts/harmonyos-sans/`（新增 3 个 woff2、改写 `harmonyos-sans.css` 与 `README.md`）、`src/style.css`（`body` 字体声明）、`shared/helpers/chartFont.ts`（ECharts 字族串须与 `--font-body` 同步）、`views/LoginView.vue`（页脚字体声明）、`tests/dashboard/p1/__snapshots__/chartOption.spec.ts.snap`（快照中的 `fontFamily`）
- 构建与工具：`frontend/package.json`（`predev` / `prebuild`）、`.gitignore`（woff2 需可入库）、`utils/fetch_fonts.py`（转码 + 产物校验）
- 文档：`frontend/AGENTS.md` 技术规范第 4 条字体段；`.agents/skills/doodle-craft/SKILL.md` 风格一段与 `references/tokens.md` §1.5（技能规则要求偏离默认后必须登记回）
- 体积：仓库 +约 12.3MB；首屏字体下载由「TTF 24.11MB（经 `GZipMiddleware` 后约 16.2MB）」降为「woff2 约 12.3MB（已压缩，gzip 无额外收益）」
- 未覆盖：AI 执行报告 HTML 的字体（仍内联品牌字、正文走鸿蒙或系统栈），本轮不动
- 回滚：`--font-body` 首族换回 `TaskPilotNaipao`/`TaskPilotChinese`、删 `--font-hand`、`--font-card-title` 改回 `var(--font-body)`、`@font-face` 的 `src` 改回 TTF、`.gitignore` 恢复忽略 woff2、恢复 `predev`/`prebuild` 取字体、`README.md` 与 `AGENTS.md` 与技能文档同步回退
