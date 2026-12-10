## Why

「新建任务」弹窗有三个直观问题：

1. 用例列表里的勾选框被撑成 18×36 的长条，和后面的用例标题不在一条基线上。原因是 `frontend/src/style.css` 给 `.el-dialog` 里所有非 Element 输入框都套了文本输入外观（`min-height: 36px` + 左右内边距），原生 `input[type=checkbox]` 也被套上，选择器自己的 16×16 规则因优先级更低打不过它。
2. 「用例来源」还留着「本地 YAML」分支，可以上传一份里程碑文件；平台用例已经覆盖同一条链路，这个分支长期没人用，还让左栏多出一段与主流程无关的 UI。
3. 「工作流」独占一整行，「设备」却挤在左栏，两个都是选中即用的单选项，视觉上不该分家。

## What Changes

- 勾选框改成真正的正方形（宽高相等、无左右内边距），并与用例标题首行垂直对齐；根因修复放在弹窗输入外观规则上，让它不再作用到 checkbox / radio。
- 删掉「本地 YAML」用例来源：去掉来源切换、YAML 文件上传与里程碑提示，用例输入只剩平台用例选择器；提交载荷固定走 `case_source=platform` + `case_ids`。
- 弹窗顶部改成一行并排：左侧「工作流」，右侧「设备」（仅 UI 自动化工作流有设备；材料类工作流工作流独占整行）。设备从原来的左栏挪到这一行。
- 左栏只剩「本次选用例」摘要，右栏仍是平台用例选择器。

## 关联文档

无 PRD。依据：`openspec/specs/sop-run-case-picker/spec.md`（弹窗布局与选择器）、`openspec/specs/task-card-sop-form/spec.md`（新建任务表单）、`openspec/specs/task-list-module/spec.md`（任务创建按种类切换输入）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `sop-run-case-picker`：布局改为「工作流 + 设备一行 + 两栏」，删掉来源切换，补勾选框形状与对齐口径。
- `task-card-sop-form`：用例来源只剩平台用例，提交载荷去掉 `yaml`/`config`。
- `task-list-module`：任务创建按种类切换输入里，UI 自动化一项只提平台用例。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（模块） | `modules/task-list/components/TaskCreateDialog.vue`、`TaskCreateDialog.style.css`、`CasePicker.style.css`、`helpers/task-create.ts`、`api/tasks.ts` |
| 代码（共享层） | `frontend/src/style.css`：弹窗输入外观排除 `[type=checkbox]` / `[type=radio]` |
| API | 不变。`/api/tasks/submit/` 仍接受 `config` 文件，只是前端不再发 |
| DB | 无 |
| 测试 | `frontend/tests/task-list` 里与 YAML 来源相关的用例改写为平台用例口径；补勾选框几何断言 |
