## 背景

2026-12-01 连续三轮需求方指令把平台的文字基线整体换掉：

1. 侧栏中文改手写体 `乐米拾光手札体`，拉丁 `乐米小奶泡体`；
2. 默认字体从鸿蒙黑体换成手写体栈，鸿蒙只保留为回退；
3. 换字体后旧字号不适用，指定 **正文 20 / 标题 24 / 小标签 16**，三档均加粗。

前两轮已落代码并登记进 `doodle-craft` 的令牌检索表，但没有动 OpenSpec 规格，导致 10 份规格里 45 处 `14px` / `12px` 断言与代码反向。本轮把它们对齐。

## 决策

### 1. 只改 T0 两个字号值，不逐个组件改

先做了静态核查：`frontend/src` 下 `font-size` 的 px 字面量在 10–19px 区间内命中 **0 处**，所有 UI 文本都取 `--app-size-*`。因此改 `tokens.css` 的 `--font-size-xs`（12→16）、`--font-size-sm`（14→20）即可全站生效，不需要扫组件。

代价是语义刻度出现两对同值：`xs = md = 16`、`sm = lg = 20`。取舍是**按角色分工而不是按数值单调**——16 档承载"状态 / 注释 / 小标签 / 表头 / 按钮文字"，20 档承载"正文 / 段落标题"。若强行保持 7 个互不相同的值，就得引入 18px 这类需求方没指定的档位，反而偏离口径。

### 2. 字重：全局合成加粗，并统一四处 `none`

手写体三支（Cabin Sketch 除外）只有 400 真字重，700/800 只能靠 `font-synthesis: weight`。原来的 `none` 散落在 `/tasks` 试点、`cards.css`、`workbench-theme.css`、`SketchCard.vue` 四处，是"页面/卡片手动换字体、正文还是鸿蒙"时期的产物；现在全站同一支字体，保留 `none` 会让卡片和 `/tasks` 比其它页面细一档。因此 `body` 统一声明 `weight`，四处 `none` 全改为 `weight`（显式保留，便于以后按组件回退）。

### 3. EP 字号映射重排

旧映射是 `lg / md / md / sm / xs / xs`（20 / 16 / 16 / 14 / 12 / 12）。在 `sm` 变 20 之后会出现 `base(20) > medium(16)` 的倒挂，因此重排为 `xl / lg / sm / sm / xs / xs` = 24 / 20 / 20 / 20 / 16 / 16，保持单调递减，`base` 与 `medium` 同档（EP 的 large 与 medium 在平台没有独立语义）。

### 4. 表单控件补 `font-family: inherit`

`.el-input__inner` / `.el-textarea__inner` / `.el-range-input` 没有任何 `font-family` 声明，UA 样式给表单控件兜底 Arial —— 原来全站是鸿蒙时不易察觉，换成手写体后输入框会成为唯一的"外来字"。补 `inherit` 让它跟随 `--font-body`，而不是在 EP 令牌里再复制一份字体栈。

### 5. `/tasks` 试点退场方式：保留类名、退化为 no-op

试点类 `task-font-pilot` 是上一份规格的硬约束（页面根 MUST 带该类），测试与模块文档也引用它。本次不删类、不删文件，只把它做的三件事收敛为两件（`--app-font` / `--el-font-family` 指向卡片栈），并去掉 `font-synthesis: none`。它在全局默认下等价于空操作，既满足"页面根带类"的历史断言，又不会造成第二套口径。

### 6. 鸿蒙退位但策略保留

`--font-body` 保留 `HarmonyOS Sans SC` 作为回退链第一位；`public/fonts/harmonyos-sans/` 三份官方 TTF、`@font-face`、`python -m utils.fetch_fonts` 幂等取用、`npm run dev/build` 的"取用失败不阻断"、`tests/perf` 对该字体 URL 的校验全部不动。这样断网、缺字、字体未就位三种情况下页面的可读性由鸿蒙兜底。

### 7. 明确不改的部分

- AI 执行报告 HTML（`engines/ae_harness/event/render.py`）正文仍按 `ae-harness-report-render` 首选鸿蒙，只有品牌标题用字酷飞扬 —— 报告是可下载/可离线的独立文档，不跟随平台默认字体。
- 间距、圆角、阴影、动效、字号以外的刻度一律不动。
- 不为字号抬升重排列宽：`/tasks` 用例列、`/bugs` 搜索框会出现省略号，属于已知代价，已在验收里记录。

## 风险与回滚

- **截断增加**：`/tasks` 表格截断元素 18 → 41，平台助手卡角色行出现省略，`/bugs` 搜索框 placeholder 被截断。若不可接受，最小改动是给表格单元格与卡片副标题压回 `--app-size-md`（16），或放宽对应列宽。
- **12px 消失**：审计/日志类密集文本（时间戳、编号）现在是 16，横向占位变大。
- **报告与页面字体不再一致**：报告仍是鸿蒙，属有意为之。
- **回滚**：`--font-body` 首族换回 `HarmonyOS Sans SC`；`--font-size-xs/sm` 改回 12/14；删 `body` 的 `font-weight: 700` 与三处 `font-family: inherit`；四处 `weight` 改回 `none`。五步之内可完全还原。

## 验证

1. `cd frontend && node tests/check-style-gates.mjs`：字号下限 / 令牌引用 / 几何尺度四批通过
2. `npx vitest run`：95 文件 / 590 条通过
3. CDP 实测计算值：`body` = 20px / 700；表格单元格 20、列头 16、页面标题 24；`.el-input__inner` 首族 = `TaskPilotNaipao`
4. 逐页截图：登录页、`/dashboard`、`/tasks`、`/bugs`、`/cases`、`/ai-assistant` 无溢出与重叠；截断数量对比记入 proposal 的 Impact
5. 字号集合扫描：可见文本字号只落在 16 / 20 / 24 / 32 / 42 / 48，不出现 13px 与 13.33px
