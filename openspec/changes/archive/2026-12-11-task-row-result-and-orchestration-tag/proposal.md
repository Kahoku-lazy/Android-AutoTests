## Why

任务行的「执行状态」是一枚文字胶囊：一行里它最宽，读起来还要看字。而成功/失败本来就只有两种，用符号更快；执行中与暂停是「还在走」，用动效更能说明它没停。

「编排」（sop / goal / team）上一单随三列一起被删了，但它是行内最有用的分类信息之一——它是标签，不是长文本，收回来当一个标签即可，不必占一列文字。

## What Changes

- 「执行状态」列改名为「结果」：成功 ✅、失败 ❌、执行中与暂停用动效 Loading 圆圈、待执行/中断/取消保留小字文字（不把「取消」误读成失败）。每个符号都带可读名（悬停提示真实状态文案）。
- 恢复「编排」列，紧跟工作流列：内容是一个标签，文案沿用平台既有口径「SOP / 目标 / 团队」，悬停给出官方编排键 `sop` / `goal` / `team`。
- 种类与附件两列继续保持不展示。

## 关联文档

依据：`openspec/specs/ai-task-list/spec.md`（任务行内容）、`openspec/specs/workflow-orchestration-kinds/spec.md`（编排只取 `sop` / `goal` / `team`）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `ai-task-list`：行内列集合补回「编排」，新增「结果列用符号表达」的口径。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（模块） | `modules/task-list/components/TaskBoard.vue`（列集合、结果单元格、编排标签、动效样式）、`helpers/task-card.ts` 或 `constants.ts`（结果符号判定） |
| API / DB | 不变，`status` / `orchestration` 早已在响应里 |
| 测试 | `tests/task-list/p0` 补结果符号判定与列集合断言 |
| 可读性 | 符号必须带可读名与悬停提示；`prefers-reduced-motion` 下停用旋转 |
