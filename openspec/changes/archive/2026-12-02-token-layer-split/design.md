## 现状实测（2026-12-02 扫描，可复跑 `temps/strict-matrix.mjs`）

| 事实 | 数值 |
|---|---|
| 真实消费引用（剔除令牌定义内部 381 次互引） | **3388** |
| 其中 `tokens.css` 承担 | 973（28.7%） |
| 10 个业务模块承担 | 2415（71.3%） |
| 参数分布 | 颜色 1505 · 几何 724 · 字体 707 · 组件局部 271 · 动效 161 · 层级 11 · 阴影 9 |
| 需搬入令牌层 | 侧栏 39 条 + 模块私有 11 条 + 消费点裸色 9 处 + 非令牌 hex 6 处 |
| 模板内联色值 | 0 处（可直接禁止） |
| 图表常量 | `chartTheme.ts` 8 个 hex |

## 决策

### D1 · 模块用「同名覆盖」，不用新命名空间

`DoodleBtn` 只写 `var(--ink)`，它不认来源文件。要让共享件在模块内变色，模块文件只能**用同名再赋真值**：

```css
.bug-workbench {
  --ink: #1e1e24;
  --app-space-md: 16px;
}
```

**收益**：调用点 0 处改动（2415 次引用一个都不用改名）。
**备选（否决）**：`--bug-ink` 命名空间 —— 需改 2415 处调用点，且共享件仍读旧名，等于白改。

### D2 · 模块文件「全量」而非「只写差异」

规则要求"模块的参数都在自己的令牌中"，因此模块文件必须覆盖它用到的**全部**参数名（实测每模块 25–50 个），而不是只写与平台不同的那几个。
**代价**：约 400–500 条声明；**收益**：模块真正自持，平台文件改动不影响模块。

### D3 · 侧栏独立成 `tokens/sidebar.css`

侧栏属平台层但不属"模块"，39 条 `--sidebar-*` 从 `AppSidebar.style.css` 搬出，独立文件便于定位。

### D4 · `--el-*` 不允许模块覆盖

弹层（dialog/drawer/popper）Teleport 到 `body`，不在模块页根子树内。允许覆盖会造成"页面内模块色、弹窗里平台色"的分裂，因此 `--el-*` 只能由 `tokens.css` 提供。

### D5 · 已知后果：模块不随主题

模块文件写死真值，`[data-theme]` 只能覆盖平台层。将来做深色主题时，模块需各写一份 `{module}.dark.css`，或届时改回 `var()` 引用。此条写进 design，避免误以为改 `tokens.css` 能全站换肤。

## 迁移清单

| 源 | 目标 | 数量 |
|---|---|---|
| `AppSidebar.style.css` 的 `--sidebar-*` | `tokens/sidebar.css` | 39 |
| `modules/ai-assistant/tokens.css` | `tokens/ai-assistant.css` | 6 |
| `modules/case-manager/tokens.css` | `tokens/case-manager.css` | 5 |
| `DoodleBtn` / `KpiCard` / `SketchCard` 裸色 | `tokens.css` 现有原子 | 9 |
| 其它非令牌样式文件 hex | `tokens.css` | 6 |

## 门禁改造（`check-style-gates.mjs`）

```js
const TOKEN_DIR = /^shared\/styles\/tokens(\.css|\/.+\.css)$/   // 路径白名单
// ① 白名单外出现颜色/尺寸字面量 → 硬失败
// ② 令牌文件里的字面量必须在 token-values.json（现有 83 原子值 + 新增）
// ③ tokens/{module}.css 的选择器必须是该模块页根类（如 .ai-workbench）
```

保留现有 G1/G8/G11（原子唯一、调色板白名单、数量上限）；G2 由"非 `--color-*` 禁字面量"改为上述路径白名单，`--theme-*` 例外随之并入白名单。

## 风险

| 风险 | 处置 |
|---|---|
| 模块文件全量后与平台值分叉（同一 `--ink` 两处不同） | 门禁③ 之外增加"模块文件的值必须来自调色板"校验；值不一致时评审可见 |
| 400–500 条新增声明产生死令牌 | 任务里加"模块文件每条声明必须被该模块消费"的检查脚本 |
| 组件局部 271 条别名归类不清 | 本单不强行归类，保留在组件内且值为 `var()`；列为后续项 |
| 图表例外被滥用 | 例外只认 `chartTheme.ts` 路径，其它位置出现 hex 仍失败 |

## 验收

- `cd frontend && npm run lint:styles` 全绿，且注入反例（模块内写 `#fff`）时失败。
- `npx vue-tsc --noEmit` 无新增错误。
- 6 路由（登录/仪表盘/任务/用例/报告/对话）截图与改前**逐像素一致**。
- `modules/**` 自定义属性声明数 = 0。
- 每个 `tokens/{module}.css` 的声明全部被该模块消费（无死令牌）。
