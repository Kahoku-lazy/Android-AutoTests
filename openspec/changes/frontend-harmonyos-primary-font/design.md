## Context

动机见 `proposal.md` — Why。方案只依赖以下现状：

- 字体栈单一真源在 `frontend/src/shared/styles/tokens.css`：`--font-body`（现为 `"TaskPilotNaipao", "TaskPilotChinese", "HarmonyOS Sans SC", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`）、`--font-card*`、`--font-brand`，别名区 `--app-font*` 指向它们。
- 字体声明分三处：`frontend/index.html` 用 `<link>` 引 `public/fonts/harmonyos-sans/harmonyos-sans.css`（鸿蒙 400/600/700，TTF）；`shared/styles/card-fonts.css` 声明手写体三支 woff2；`src/style.css` 声明品牌字 `Ziku FeiYang`。
- 鸿蒙三档 TTF 实测 8.09 / 8.02 / 7.99MB（合计 24.11MB），不入库（`.gitignore` 忽略 `*.ttf`），由 `python -m utils.fetch_fonts --soft` 从华为发行包现取并解压，`predev` / `prebuild` 各调一次。
- 后端 `GZipMiddleware` 已启用；`mimetypes` 认得 `font/woff2` 与 `font/ttf`。
- AI 执行报告（`engines/ae_harness/event/render.py`）的 `--app-font` 已首选鸿蒙，并 `@import` 平台那份 `harmonyos-sans.css`。
- 样式门禁（`npm run lint:styles`）只校验字号下限、令牌唯一性与引用完整性、几何尺度，不断言字族，也不读字体文件。

**实测数据（本机 `fontTools 4.69.1` + `brotli`）**：Regular 档 TTF 8.09MB → `gzip -9` 5.39MB（67%）→ woff2 4.12MB（51%）。woff2 已自带压缩，HTTP gzip 不再有收益。

## Goals / Non-Goals

**Goals:**

- 全站默认字体换成鸿蒙，且**主字体一定在位**（不因机器、网络、CI 而退化）。
- 手写体不消失，收敛为唯一一个装饰位（卡片标题），视觉上保留手稿气质。
- 规格、代码、文档三者口径一致：退役两条冲突的主规格要求，改动同步到 `frontend/AGENTS.md` 与技能参考。

**Non-Goals:**

- 不改字号三档刻度、间距 / 圆角 / 阴影 / 动效、路由、接口、数据。
- 不改 AI 执行报告的渲染逻辑与其字体内联策略（本轮只验证它仍正常）。
- 不做字体子集化（属对字体的实质改动，且会引入生僻字回退）。
- 不引入 Git LFS。

## Decisions

### 1. 字体栈重排：鸿蒙占 `--font-body`，新增 `--font-hand` 承载装饰位

```css
--font-body: "HarmonyOS Sans SC", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
--font-hand: "TaskPilotNaipao", "TaskPilotChinese", "HarmonyOS Sans SC", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
--font-card: var(--font-body);
--font-card-title: var(--font-hand);
--font-card-number: "TaskPilotLatin", var(--font-body);
--font-brand: "Ziku FeiYang", "HarmonyOS Sans SC", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
```

`--font-hand` 自带完整回退链，所以 `--font-card-title` 直接取它即可，不必再拼第二段族列表。

**为什么叫 `--font-hand` 而不是 `--font-decor`**：主规格禁止 T0 原子名含使用场景名，`--font-brand` / `--font-mono` 属已登记的「字族角色」命名，`--font-hand` 与之同级（按字体风格命名，不是按页面场景命名）。`--font-decor` 才是场景名，会被判违规。

**备选**：把卡片标题直接写死手写体族名 —— 被令牌规则否决（样式里不得出现字族字面量）；彻底删掉手写体 —— 被需求方否决（要保留装饰位）。

### 2. 资产形态：官方 TTF 无损转 woff2 入库，TTF 继续不入库

- 用 `fontTools` 设 `flavor = "woff2"` 转码，入库三个 woff2（约 12.3MB），`@font-face` 的 `src` 改指向 woff2。
- `.gitignore` 继续忽略 `*.ttf`，因此官方原包永远不进仓库，仓库里只有「容器格式不同、表数据相同」的副本 —— 这正是本次认下的许可解读。
- `utils/fetch_fonts.py` 角色改变：从「构建期自动取用」改为「升级 / 重建工具」，即拉原包 → 解出 TTF 到临时目录 → 转码 → 覆盖 `public/fonts/harmonyos-sans/*.woff2`。TTF 落 `temps/`，不进 `public/`。

**备选**：TTF 直接入库（+24.11MB，仓库过重）；继续现取不入库（离线不可靠，与「主字体必须在位」矛盾）；只入库子集化字体（体积最优但要重切字形，属实质修改且生僻字回退）。

**体积账**：仓库 +12.3MB；首屏字体下载从「TTF 24.11MB，gzip 后约 16.2MB」降到「woff2 12.3MB，gzip 无增益」。

### 3. 构建期硬校验字体在位，缺了就失败

- 新增 `frontend/tests/check-fonts.mjs`：检查三个 woff2 是否存在且大小在合理区间，缺失即非零退出并打印 `python -m utils.fetch_fonts` 重建指令。
- `package.json` 的 `predev` / `prebuild` 由「调 `fetch_fonts --soft`」改为「调 `node tests/check-fonts.mjs`」，构建不再访问外网。

**为什么不用 Vite 插件**：这是静态资产存在性检查，一行脚本足够，插件会把它塞进构建流程深处反而难排查。**为什么不只在 `fetch_fonts` 里查**：CI 与后端机不会跑 `fetch_fonts`，覆盖不到真正会缺字体的场景。

### 4. 保留 `body { font-synthesis: weight }`

鸿蒙 400 / 600 / 700 是真字重，浏览器优先取真字形；但 `--font-weight-heavy`（800）在鸿蒙里没有对应档，删掉合成声明会让 800 的标题直接按 700 渲染、视觉变轻。保留它对真字重无副作用，只在无真字形时生效。

**备选**：改成 `none` 并把全站 800 降为 700 —— 要动大量样式且超出本次范围。

### 5. 手写体只剩「卡片标题」一个落点

品牌位已归 `Ziku FeiYang`（侧栏品牌、页头、登录 Hero、执行报告品牌标题），手写体没有第二个角色。卡片标题是短文本、装饰性强、且现状本来就用手写体（16px 中文手写体笔画偏糊的代价不新增），因此作为唯一装饰位。`--font-card-number` 继续由 Cabin Sketch 打头，那属于数字装饰，与手写体正交。

### 6. 报告面不动，但要回归验证一次

`render.py` 的 `@import` 指向平台那份 `harmonyos-sans.css`，我们把 `src` 改成 woff2 后，报告在联网打开时会取到 woff2（现代浏览器均支持），断网仍回退系统字体栈 —— 行为不变。因此报告无需改代码，但必须在验收里实开一份报告确认。

### 7. 连带同步点

- `shared/helpers/chartFont.ts` 里 ECharts 用的字族串是硬编码（canvas 读不到 CSS 变量），必须与新的 `--font-body` 完全一致，否则图表中文与页面正文不同族。
- `tests/dashboard/p1/__snapshots__/chartOption.spec.ts.snap` 的快照内含旧字族串，需更新。
- `frontend/AGENTS.md` 技术规范第 4 条、`.agents/skills/doodle-craft/SKILL.md` 与 `references/tokens.md` §1.5 都要登记新口径（技能规则 3 要求偏离默认后必须回写）。

## 模块防火墙自检

- 跨 App import：无。本变更只改 `frontend/` 的样式、静态资源、一个 node 校验脚本与一个 Python 工具脚本。
- 跨 App import service / runner / consumer：无。
- INSERT / UPDATE / DELETE 收敛到 `api.py`：无新增写操作，不触数据库。
- 前端不直连数据库、仪表盘不做写操作：保持。
- 未引入任何新跨模块依赖。

## Risks / Trade-offs

- [仓库永久 +12.3MB 字体二进制] → 一次性代价，换来「主字体必然在位」；后续若要减负，正解是子集化而非回到现取，另开变更评估。
- [报告面与本平台共用同一份 `harmonyos-sans.css`，改 `src` 会同时影响报告] → 已验证报告断网时本就回退系统字体栈；验收里实开一份离线报告确认不白屏、不报错。
- [正文换成鸿蒙后字面密度与手写体差别明显，可能出现截断、换行变化] → 变更前跑一次全页面截图比对，重点看登录页页脚（文案同时变长）、`/tasks` 表格、`/dashboard` 卡片标题、侧栏。
- [手写体收敛到卡片标题后，三支 woff2（约 2.7MB，其中拾光手札 2.5MB）仍会为卡片标题下载] → 相对现状不是新增负担（现状它是全局默认）；是否继续为「只做卡片标题」付这笔体积，列入 Open Questions。
- [`.gitignore` 与 `.gitattributes` 若存在 `*.woff2` 相关规则会阻止入库] → 落地时先 `git check-ignore` 验证，再 `git add -n` 确认三个 woff2 真的会被跟踪。
- [鸿蒙 TTF 版本若不统一，转出的 woff2 与 README 记录的版本对不上] → 转码脚本校验 `name` 表版本号与文件大小，与 README 表格对齐。

## Migration Plan

一次性切换，无数据迁移、无接口变更。

1. 转码并把三个 woff2 移入 `public/fonts/harmonyos-sans/`，改 `harmonyos-sans.css` 的 `src`。
2. 改 `tokens.css`（`--font-body` / 新增 `--font-hand` / `--font-card-title`）。
3. 改 `style.css`、`chartFont.ts`、快照、登录页页脚声明。
4. 换 `predev` / `prebuild` 为字体校验脚本，新增 `tests/check-fonts.mjs`；改造 `utils/fetch_fonts.py`。
5. 同步三个文档（`frontend/AGENTS.md`、技能 `SKILL.md`、`references/tokens.md`、`harmonyos-sans/README.md`）。
6. 验证：`npm run lint:styles` + `npx vue-tsc --noEmit` + `npm run build` + 全页面目检 + 离线报告打开。

**回滚**：`git revert` 单个提交即可整体回退（字体资产、令牌、脚本、文档都在同一变更内）；若只回滚字体资产，需同时把 `predev` / `prebuild` 改回调 `fetch_fonts`。

## Open Questions

- 卡片标题之外是否还需要第二个手写体落点（例如页面分区标题）？本轮只给一个，后续按需新增 `--font-hand` 消费点即可，不影响规格。
- 为「只做卡片标题」继续付出三支手写体 woff2（约 2.7MB）是否值得？若要收敛，需另开变更把 `--font-card-title` 也换成鸿蒙并下架 `card-fonts.css`。
- 报告在完全离线、且客户端无任何中文字体时的排版退化程度是否需要专门对齐？本轮不动。
