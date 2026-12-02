## 1. 字体资产转码与入库

- [x] 1.1 用 `fontTools`（`flavor = "woff2"`）把三档官方 TTF 转成 woff2 并落到 `frontend/public/fonts/harmonyos-sans/`，TTF 只留在 `temps/`；验证：三个 `.woff2` 存在、合计约 12.3MB，且用 `fontTools` 解出 `glyf` / `name` / `OS/2` 与源 TTF 逐表一致、字形数不变
- [x] 1.2 验证 woff2 确实可入库而 TTF 仍被排除；验证：`git check-ignore -v` 对 `.woff2` 无命中、对 `.ttf` 命中 `.gitignore`，`git add -n` 显示三个 `.woff2` 为新增且不出现 `.ttf`
- [x] 1.3 把 `harmonyos-sans.css` 三条 `@font-face` 的 `src` 改为 `url("./HarmonyOS_SansSC_<Weight>.woff2") format("woff2")`，保留 `font-display: swap` 与 400 / 600 / 700 字重；验证：该文件内 `.ttf` 引用命中为 0
- [x] 1.4 更新 `harmonyos-sans/README.md`：文件表与体积表改实测值，合规表第②条改为「容器格式转换（TTF→woff2），字形与表数据未改动」，升级步骤改为「取原包 → 转码 → 覆盖 woff2」；验证：README 提到的文件名与目录实际内容一一对应

## 2. 字体栈与声明改造

- [x] 2.1 改 `shared/styles/tokens.css`：`--font-body` 首族改 `HarmonyOS Sans SC`（回退 `PingFang SC → Noto Sans SC → Microsoft YaHei → system-ui`），新增 `--font-hand`（`TaskPilotNaipao → TaskPilotChinese → HarmonyOS Sans SC → 系统栈`），`--font-card` 回 `var(--font-body)`，`--font-card-title` 改 `var(--font-hand)`，`--font-card-number` 保持 `TaskPilotLatin` 打头；验证：`npm run lint:styles` 通过且 `--font-body` 族列表内不含任何 `TaskPilot*`
- [x] 2.2 确认 `src/style.css` 的 `body` 仍声明 `font-family: var(--app-font)` 与 `font-synthesis: weight`，不新增字面量字族；验证：`body` 规则内无字族字面量、`font-synthesis` 命中为 `weight`
- [x] 2.3 把登录页页脚字体声明改为「字体 HarmonyOS Sans SC」（许可条件①）；验证：打开登录页可见该文案，且不再出现手写体字样，页脚不出现溢出换行错位

## 3. 构建校验与工具改造

- [x] 3.1 新增 `frontend/tests/check-fonts.mjs`：校验三个 woff2 存在且大小在合理区间，缺失时非零退出并打印 `python -m utils.fetch_fonts` 重建指令；验证：临时移走任一 woff2 时该脚本退出码非 0 并打印指令，恢复后退出码为 0
- [x] 3.2 把 `package.json` 的 `predev` / `prebuild` 由 `python -m utils.fetch_fonts --soft` 改为 `node tests/check-fonts.mjs`；验证：断网执行 `npm run build` 成功且构建日志无字体下载动作
- [x] 3.3 改造 `utils/fetch_fonts.py`：下载官方包 → 解 TTF 到 `temps/` → 转 woff2 → 覆盖 `public/fonts/harmonyos-sans/`，幂等且外部取用失败只打印提示、exit 0、不删除已入库 woff2；验证：woff2 就位时 `python -m utils.fetch_fonts` 直出结果并 exit 0，模拟取用失败时已入库 woff2 仍完整

## 4. 连带同步

- [x] 4.1 更新 `shared/helpers/chartFont.ts` 的 ECharts 字族串，使其与新 `--font-body` 完全一致；验证：字符串逐段比对与 `tokens.css` 的 `--font-body` 相同，`npm test -- dashboard` 通过
- [x] 4.2 更新 `tests/dashboard/p1/__snapshots__/chartOption.spec.ts.snap` 中残留的旧字族串；验证：`npm test` 全绿、快照内不再出现 `TaskPilotNaipao` 作为首族
- [x] 4.3 同步三处口径文档：`frontend/AGENTS.md` 技术规范第 4 条、`.agents/skills/doodle-craft/SKILL.md` 风格段、`references/tokens.md` §1.5（新增 `--font-hand` 一行并注明装饰位归属）；验证：三处均不再表述「默认 = 手写体栈」，且都写明鸿蒙为首族、`--font-hand` 只喂 `--font-card-title`

## 5. 验证与验收

- [x] 5.1 跑通前端门禁；验证：`npm run lint:styles` 与 `npx vue-tsc --noEmit` 均通过，无新增命中
- [x] 5.2 跑通全仓门禁；验证：`python -m run check` 通过
- [x] 5.3 全页面目检字体变化；验证：登录页、`/dashboard`、`/tasks`、侧栏、AI 助手页逐页确认正文为鸿蒙、卡片标题仍是手写体，重点核对登录页页脚换行与 `/tasks` 表格截断无新增
- [x] 5.4 报告面回归；验证：生成一份 AI 执行报告，联网与断网各打开一次，正文在联网时呈鸿蒙、断网时回落系统字体栈，页面不报错不白屏
- [x] 5.5 归档前复核资产边界；验证：`git ls-files frontend/public/fonts/harmonyos-sans` 只列出三个 `.woff2` 与 `harmonyos-sans.css` / `README.md` / `LICENSE_Fonts`，无任何 `.ttf`
