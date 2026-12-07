## Why

弹层的外观已经收敛成 6 个壳（`overlay-taxonomy`）与一套 popper 皮肤（`float-layer-system`），但**视觉语言还停在纸面时代**：白得发黄的 `#f7f3e8` 底、墨灰描边、`4px 4px 0` 硬影、柠黄主按钮。品牌主色是蓝，页面里却找不到一处蓝——用户点开任何弹窗，看到的都是与品牌不相关的一套颜色。

同时，弹窗内部的控件从来没有统一规格：输入框、下拉、复选各自用 Element Plus 出厂三态，主按钮是柠黄、危险按钮是酱红，两者在同一个 footer 里并排时没有主次。**结构已经统一，颜色与控件状态没有。**

本次只换皮：把 6 个壳与它们内部的控件迁到「蓝白清爽」皮肤，主色取蓝，面取白，语义色用现有 `--c-*` 八色，字号维持 14 / 18 两档。壳的 props、宽度档位、关闭策略、36 个调用点全部不动。

## What Changes

- **皮肤口径从纸面换成蓝白**：弹窗 / 抽屉 / MessageBox / popper / toast 的面改为白，描边取 `--color-blue-82`，主行动取 `--color-blue-53`，聚焦环取 `--color-blue-68` + `--color-blue-89`，危险仍取 `--color-red-46`。
- **几何改成清爽版**：圆角 `6px 10px` → `12px`，硬影 `4px 4px 0` → `0 14px 36px rgba(70,96,198,.16)`；描边保留但降到 `--color-blue-82` 的浅线。
- **新增 5 个令牌**：`--comp-dialog-surface`、`--comp-dialog-line`、`--comp-dialog-accent`、`--comp-dialog-foot`、`--comp-overlay-shadow`；圆角沿用 `--comp-dialog-radius` 并改值，全部登记到 `frontend/tests/token-values.json`。
- **补控件三态**：输入框 / 下拉 / 复选框的默认、悬停、聚焦、错误、禁用；主按钮（蓝）、次按钮（白底蓝线）、危险按钮（红）三族；聚焦环统一 3px。
- **壳加一个语义点**：6 个模板的标题左侧加 8px 圆角色点，颜色按浮层语义取 `--c-*`（表单蓝、提示青、危险红、抽屉紫、助手品红、任务紫），外壳其余部分保持中性。
- **不动的东西**：`FormDialog` / `NoticeDialog` / `ConfirmDialog` / `DetailDrawer` / `confirm.ts` 的 props 与关闭策略；36 个调用点；`lint:overlay` / `lint:float` 两条门禁。

## Impact

- 受影响代码：`frontend/src/shared/styles/tokens.css`、`frontend/src/style.css`、4 个模板组件的 `<style>` 段（只加标题色点与页脚取色）、`frontend/tests/token-values.json`。
- 不受影响：模块侧零改动；Element Plus 版本与组件 API 不变；门禁规则不变。
- **已知风险（记录在案）**：全站骨架是手绘硬影，弹窗改成 12px 圆角 + 柔和投影后，弹窗会比卡片、表格「更新」。本次只改弹层，若评审认为分层突兀，后续单独立项统一骨架，不在本单扩围。
- 回退：本单只改令牌值与 `style.css` 规则，`git revert` 单个提交即可回到纸面皮肤；组件结构与调用点未变，无数据影响。
