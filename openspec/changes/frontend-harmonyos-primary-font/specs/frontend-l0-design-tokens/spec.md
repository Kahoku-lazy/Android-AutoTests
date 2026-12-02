## REMOVED Requirements

### Requirement: 默认 UI 字体为手写体栈，鸿蒙黑体作回退与兜底

**Reason**: 需求方指定把鸿蒙黑体提为平台主字体（2026-12-01 会话结论），本变更反转同日早些时候「默认换成手写体栈」的决策。该需求首句「`--font-body` MUST 以手写体栈为首选」与新默认正面冲突，无法靠修改措辞共存。

**Migration**: 由新增的「默认 UI 字体为鸿蒙黑体，手写体退为装饰位」承接：手写体三支 woff2、`shared/styles/card-fonts.css` 的 `@font-face`、新增的 `--font-hand` 装饰位、`font-synthesis: weight` 口径、品牌字 `Ziku FeiYang` 与三档字号刻度全部原样保留，只把首选族与装饰位的归属换过来。

### Requirement: 字体二进制不入库，缺失时按需取用且不阻断构建

**Reason**: 鸿蒙成为主字体后，「字体可能缺失且不报错」不可接受——主字体静默退化成系统黑体会让全站观感随机器与网络环境漂移，而这正是本次要把鸿蒙提为主字体时要消除的不确定性。需求方决定把字体资产转 woff2 入库（认「容器格式转换不等于许可条款②所禁止的修改」）。

**Migration**: 由新增的「字体二进制以 woff2 入库」承接：官方原包 TTF 仍不入库，但转码后的三个 woff2 入库；`python -m utils.fetch_fonts` 由「构建期自动取用」改为「按需取用并转码」的升级与重建工具；`npm run dev` / `npm run build` 不再访问外网，改为校验 woff2 是否就位。

## ADDED Requirements

### Requirement: 默认 UI 字体为鸿蒙黑体，手写体退为装饰位

`shared/styles/tokens.css` 的 `--font-body` MUST 以 `HarmonyOS Sans SC` 为首族，回退链 MUST 依序为 `PingFang SC` → `Noto Sans SC` → `Microsoft YaHei` → `system-ui`。

手写体 MUST 只以装饰位存在：`--font-hand` MUST 为 `TaskPilotNaipao`（拉丁与符号，`unicode-range` 限定）→ `TaskPilotChinese`（中文）→ `HarmonyOS Sans SC` → 系统栈，且 MUST 只被 `--font-card-title` 消费。`TaskPilotNaipao` / `TaskPilotChinese` MUST NOT 出现在 `--font-body` 或 `--font-card` 的族列表里。

`--font-card` MUST 是 `var(--font-body)` 的别名；`--font-card-number` MUST 以 `TaskPilotLatin`（Cabin Sketch）打头后回落到 `--font-body`。`--font-brand` MUST 继续以 `Ziku FeiYang` 为首族，缺字时回落到鸿蒙。

`body` MUST 保留 `font-synthesis: weight`：鸿蒙 400 / 600 / 700 由真字重渲染，`--font-weight-heavy`（800）仍由浏览器合成；各边界 MUST NOT 声明 `font-synthesis: none`。

登录页页脚 MUST 显著声明「字体 HarmonyOS Sans SC」，以满足 HarmonyOS Sans 许可条件①（软件内声明使用了该字体）。

#### Scenario: 全站默认文字由鸿蒙渲染

- **WHEN** 打开登录页、`/dashboard`、`/tasks`，读取 `body` 与 `.wb-shell` 的计算 `font-family`
- **THEN** 首族为 `HarmonyOS Sans SC`
- **AND** 回退链依序含 `PingFang SC`、`Noto Sans SC`、`Microsoft YaHei`

#### Scenario: 手写体只出现在卡片标题装饰位

- **WHEN** 读取卡片标题与卡片正文的计算 `font-family`
- **THEN** 卡片标题首族为 `TaskPilotChinese`（中文）/ `TaskPilotNaipao`（拉丁），且其回退链含 `HarmonyOS Sans SC`
- **AND** 卡片正文首族为 `HarmonyOS Sans SC`，且 `--font-body` 的族列表内不含任何 `TaskPilot*`

#### Scenario: 品牌字不受影响

- **WHEN** 检查侧栏品牌、页头标题与登录页 Hero 标题的计算 `font-family`
- **THEN** 首族仍为 `Ziku FeiYang`，缺字时回落到鸿蒙

#### Scenario: 字重按真字重与合成分工渲染

- **WHEN** 在 `/tasks`、`/dashboard`、卡片与侧栏上读取 400 / 600 / 700 / 800 文本节点的计算 `font-synthesis`
- **THEN** 计算值均为 `weight`，不存在被局部改成 `none` 的作用域
- **AND** 700 文本由 `HarmonyOS Sans SC` 的 Bold 档渲染，不依赖合成加粗

#### Scenario: 许可声明随主字体同步

- **WHEN** 打开登录页读取页脚文案
- **THEN** 文案中出现「HarmonyOS Sans SC」
- **AND** 不再声明使用了手写体作为全站字体

#### Scenario: 平台前端与执行报告重新同族

- **WHEN** 对比平台 `--font-body` 与 AI 执行报告 HTML 的正文 `--app-font`
- **THEN** 两者首族均为 `HarmonyOS Sans SC`
- **AND** 报告侧的字体内联与回退策略不变（断网时回落系统字体栈且不报错）

### Requirement: 字体二进制以 woff2 入库

`frontend/public/fonts/harmonyos-sans/` MUST 入库三个 woff2（Regular / Semibold / Bold），由华为官方原包 TTF 无损转码而来；对应 `@font-face` 的 `src` MUST 指向 woff2 并保留 `font-display: swap`。

官方原包 TTF MUST NOT 入库，`.gitignore` MUST 继续忽略 `frontend/public/fonts/harmonyos-sans/*.ttf`。

`python -m utils.fetch_fonts` MUST 保留为升级与重建工具：幂等地取用官方 TTF 并生成同名 woff2；取用失败 MUST 只打印可操作提示并以 0 退出，MUST NOT 删除已入库的 woff2。

`npm run dev` 与 `npm run build` MUST NOT 依赖外网：构建入口 MUST NOT 在缺字体时自动下载；三档 woff2 有缺失时 MUST 构建失败并打印重建指令，MUST NOT 静默退化到系统字体。

转码 MUST 是无损容器转换：解压后的字形与字体表 MUST 与官方包一致（不裁字形、不切片、不改表）。许可文件 `LICENSE_Fonts` 与 `README.md` MUST 随目录入库，`README.md` 的合规表 MUST 把第②条记为「容器格式转换（TTF→woff2），字形与表数据未改动」。

#### Scenario: 字体二进制以 woff2 入库

- **WHEN** 在全新克隆的仓库里执行 `git ls-files frontend/public/fonts/harmonyos-sans`
- **THEN** 列出三个 `.woff2` 与 `harmonyos-sans.css` / `README.md` / `LICENSE_Fonts`
- **AND** 不出现任何 `.ttf` 文件

#### Scenario: 字体声明指向 woff2

- **WHEN** 检查 `harmonyos-sans.css` 的三条 `@font-face`
- **THEN** `src` 均形如 `url("./HarmonyOS_SansSC_<Weight>.woff2") format("woff2")`
- **AND** 每条都带 `font-display: swap`

#### Scenario: 构建不依赖外网且缺字体即失败

- **WHEN** 断网执行 `npm run build`
- **THEN** 构建成功，不发起任何字体下载
- **AND** 当三个 woff2 中任意一个被删除后再次构建时，构建以非零退出码失败并打印 `python -m utils.fetch_fonts` 重建指令

#### Scenario: 转码无损可校验

- **WHEN** 用 `fontTools` 解出 woff2 的字体表并与同版本官方 TTF 比对 `glyf` / `loca` / `name` / `OS/2`
- **THEN** 表内容一致，字形数量与族名不变

#### Scenario: 取用工具幂等且不破坏已入库资产

- **WHEN** 在 woff2 已就位时执行 `python -m utils.fetch_fonts`
- **THEN** 跳过下载直出结果并以 0 退出
- **AND** 外部取用失败时只打印提示，已入库的 woff2 仍完整可读
