## Context

结构已经收口：6 个壳（`FormDialog` / `NoticeDialog` / `ConfirmDialog` / `DetailDrawer` / `confirm.ts` / `ConfirmButton`）、19 个模板调用点 + 17 个确认入口、两条门禁（`lint:overlay` / `lint:float`）。这次只解决颜色与控件状态。

现状（读自 `tokens.css:267-297`、`style.css:42-190`）：

| 项 | 现值 | 问题 |
|---|---|---|
| 面 | `--color-lime-97` `#f7f3e8` | 纸黄，与品牌蓝无关 |
| 描边 | `1px solid --color-ink-79` `#c9cacc` | 墨灰，弱对比 |
| 圆角 | `6px 10px 6px 10px` | 手绘感，与「清爽」不符 |
| 阴影 | `4px 4px 0 0` | 硬影，无层次 |
| 主行动 | 柠黄 `--c-dashboard` | 与品牌色无关 |
| 危险 | `--color-red-46` | 可保留 |
| 输入/下拉 | Element Plus 出厂 | 无统一聚焦环，蓝色高亮与主题冲突 |

原型：`temps/overlay-bluewhite-proto.html`（A 蓝白纸感 / B 蓝白清爽两套皮肤，评审选定 B）。

## Decision

**选 B（蓝白清爽）**：白面、蓝线、12px 圆角、柔和投影。理由：

1. 蓝白 + 柔和层次最贴近「干净的工具」定位，弹窗是打断态，视觉重量应当低于页面内容，硬影会把弹窗推得比页面还重。
2. A 只换色不换几何，改造成本最低，但「纸黄 + 蓝」的组合会让弹窗与页面同时显得脏；评审已在原型上否掉。
3. 圆角与投影都已是令牌，改值不影响组件结构。

**代价与处置**：全站卡片、表格仍是手绘硬影，弹窗会比它们「新」。本单只改弹层，并在 proposal 的 Impact 里记了风险；若评审后续要求统一，另开 `frontend-skeleton-softening`，不在此扩围。

## 几何与令牌映射

| 项 | 现值 | 目标 | 取值来源 |
|---|---|---|---|
| 面 | `--comp-dialog-bg: --color-lime-97` | 白 | `--color-white` |
| 描边 | `--comp-dialog-border: 1px solid --color-ink-79` | 蓝线 | `1px solid var(--color-blue-82)` |
| 圆角 | `--comp-dialog-radius: 6px 10px` | 12px | 字面量，登记 `token-values.json` |
| 阴影 | `--comp-dialog-shadow: 4px 4px 0 0 --color-indigo-13` | 柔和 | 新增 `--comp-overlay-shadow: 0 14px 36px rgba(70, 96, 198, 0.16)` |
| 主行动 | 柠黄 `DoodleBtn tone="yellow"` | 蓝实心 | 复用 `--color-blue-53` / `--color-blue-42`（悬停） |
| 危险 | `--comp-btn-danger-*` | 不变 | 已登记 |
| 聚焦环 | 无 | 3px `--color-blue-89` | 新增 `--comp-field-focus-ring` |
| 页脚底 | `--comp-dialog-bg` 派生 | `#f7fbff` | 新增 `--comp-dialog-foot` |
| popper | 纸面 + 硬影 | 白面 + 同款柔和影 | `--comp-popper-*` 改引用 `--comp-overlay-shadow` |

新增令牌（5 个）：`--comp-dialog-surface`、`--comp-dialog-line`、`--comp-dialog-accent`、`--comp-dialog-foot`、`--comp-overlay-shadow`；`--comp-dialog-radius` 改值。全部登记 `frontend/tests/token-values.json`，否则 `lint:styles` 批 5 会拦。

## 语义色点

6 个壳各带一个 8px 圆角色点，颜色只取 `--c-*` 与危险色：

| 壳 | 色点 |
|---|---|
| 表单（新建/编辑） | `--c-workflow`（青蓝，内容型） |
| 提示 | `--c-workflow` |
| 危险确认 | `--comp-btn-danger-bg` |
| 侧滑详情 | `--c-case`（青） |
| 助手相关弹窗 | `--c-ai` |
| 任务相关弹窗 | `--c-task` |

色点由壳内部按语义取默认值，模块不传色。除色点外，头部与正文保持白色。

## 控件规格

| 控件 | 默认 | 聚焦 | 错误 | 禁用 |
|---|---|---|---|---|
| 输入 / 下拉 | 1px `blue-82`、白底、36px 高、8px 圆角 | 边框 `blue-68` + 3px `blue-89` 外环 | 边框 `red-46` + 3px `red-83` 外环 | 文字 `ink-79`、底 `#f7fbff` |
| 主按钮 | `blue-53` 底、白字、8px 圆角、34px 高 | 外环 `blue-89` | — | 底 `blue-89`、字 `blue-42` |
| 次按钮 | 白底、`blue-82` 边、`blue-42` 字 | 底 `blue-89` | — | 同上 |
| 危险按钮 | `red-46` 底、白字 | 外环 `red-83` | — | 底 `red-83`、字 `red-29` |
| 复选 | 16px、选中 `blue-53` | 外环 | — | 文字 `ink-79` |

字号只取 14（控件）与 18（标题），与 `lint:styles` 批 1 一致。

## 分批

| 批 | 内容 | 可见结果 |
|---|---|---|
| P0 | 5 个新令牌 + `--comp-dialog-*` 改值 + `style.css` 的 dialog / drawer / messagebox 面 | 所有弹窗变白底蓝线圆角 |
| P1 | 按钮三族、输入 / 下拉 / 复选五态、页脚底 | 弹窗内部控件统一 |
| P2 | popper / toast 对齐 + 壳的语义色点 | 全平台浮层同一套

## Non-goals

- 不改 6 个壳的 props、宽度档位、关闭策略。
- 不改 36 个调用点。
- 不统一页面骨架（卡片 / 表格的硬影不动）。
- 不改门禁规则，只保证它们继续通过。
