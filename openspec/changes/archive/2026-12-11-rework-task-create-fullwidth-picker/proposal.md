## Why

「本次选用例」那张摘要卡与选择器顶部的「已选 N 条」、底部状态行的「已选 N 条用例 · 可以开始」重复，却占掉左栏 320px，把用例列表挤窄。弹窗现在只有两层信息：第一层工作流与设备，第二层就是要勾的用例——中间不该再插一列。

## What Changes

- 删掉「本次选用例」摘要卡与它的左栏，用例选择器占满整行宽度。
- 已选条数继续由选择器面板头与弹窗底部状态行显示，清空动作仍在选择器工具条。
- 选择器列表与项目栏的视口从 320px 提到 420px，用掉左栏腾出的纵向空间。
- 随之删掉已无生产调用的 `summarizePicked` / `findCase` / `PickedSummary` 与它们的用例。

## 关联文档

依据：`openspec/specs/sop-run-case-picker/spec.md`（运行弹窗布局与已选口径）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `sop-run-case-picker`：弹窗只分两层，选择器全宽；已选口径由「左栏摘要」改为「面板头 + 底部状态行」。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（模块） | `TaskCreateDialog.vue`（删 aside 与 grid）、`TaskCreateDialog.style.css`（删 grid/side/summary 样式）、`CasePicker.style.css`（视口高度）、`helpers/case-picker.ts`（删摘要工具） |
| API / DB | 不变 |
| 测试 | `tests/task-list/p0/case-picker.spec.ts` 删除摘要相关用例 |
