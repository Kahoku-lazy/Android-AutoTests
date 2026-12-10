## 背景

改动集中在一个弹窗，但横跨三个既有 capability：布局与来源切换属 `sop-run-case-picker`，表单字段与提交载荷属 `task-card-sop-form`，工作流种类切换属 `task-list-module`。勾选框的根因不在模块内，而在共享层的弹窗输入外观规则。

## D1 勾选框：改根因，不在模块里加特例

`frontend/src/style.css` 的 `.el-dialog input:not(.el-input__inner):not(.el-checkbox__original):not(.el-radio__original):not([type="file"])` 给弹窗里所有非 Element 输入框套文本输入外观（`min-height: 36px`、左右内边距、圆角）。选择器里的原生 `input[type=checkbox]` 命中了它，实测被撑成 18×36：模块内 `.case-picker__row input` 的 `16×16` 被优先级更高的那条规则覆盖。

方案：在共享层那条规则上补 `:not([type="checkbox"]):not([type="radio"])`，让文本输入外观不再作用于勾选框；选择器侧只保留「正方形 + 首行对齐」的自有规则（显式 `padding: 0`、等宽高、`box-sizing: border-box`）。

- 备选（否决）：只在 `CasePicker.style.css` 里把优先级堆高（加 `.el-dialog` 前缀）。否决理由：弹窗组件样式反向依赖弹窗类名，且其它弹窗里的勾选框仍会被撑高。
- 影响面：全仓 `input[type=checkbox]` 只有 3 处，其中 2 处在 ops-console 表格（不在弹窗），1 处就是本选择器，故实际影响只有本弹窗。
- 对齐：行仍是 `align-items: flex-start`，勾选框 `margin-top` 保持 `--app-space-2`。14px 正文 × `--app-line-height-snug` 的行盒约 17.5px，16px 方框居中偏上 0.75px，视觉上即首行对齐；标题裁到两行时勾选框留在首行。

## D2 删掉本地 YAML 来源

删除范围：`TaskCreateDialog.vue` 的来源分段（`ControlSeg`）、YAML 文件选择、里程碑面板、`switchSource` / `onSourceChange` / `onFile`、`source` 与 `yaml` 状态；`helpers/task-create.ts` 的 `TaskCreateInput.source` / `yamlName` 与对应分支；`api/tasks.ts` 的 `yaml` 入参与 `case_source` 派生。

后端不改：`/api/tasks/submit/` 仍接受 `config` 文件，历史 YAML 任务与外部脚本调用不受影响，只是前端不再发。

- 备选（否决）：连后端 `case_source=yaml` 一起删。否决理由：属于接口与执行链路的退役，收益不明、回归面大，本次只做 UI 下线。

## D3 工作流与设备并排一行

顶部新增 `.task-create__row`（两列 grid，`--app-space-lg` 间距）：

- UI 自动化：左工作流、右设备；
- 材料类：`is-single`，工作流独占整行；
- ≤1023px：回退单列（沿用现有媒体查询断点）。

设备从 `aside` 挪到这一行后，`aside` 只剩「本次选用例」摘要；两栏 grid 的列宽保持 320px + 剩余，窄屏仍回退单列。

## 风险

- [勾选框变回浏览器原生外观] → 选择器已有 `appearance: none` 与自绘勾号，仍是自绘方框；实测宽高相等。
- [其它弹窗受共享层规则影响] → 已确认全仓弹窗内没有其它原生 checkbox / radio。
- [提交链路口径变化] → `case_source` 固定 `platform`，`case_ids` 至少 1 条由校验保证；后端契约不变。
- [窄屏布局] → 顶部一行与两栏都走同一条媒体查询，一并回退。
