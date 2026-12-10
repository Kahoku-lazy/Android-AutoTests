## 背景

一列一符号 + 一个标签，改动都在前端；数据早已在 `GET /api/tasks/` 里（`status`、`orchestration`）。

## D1 结果符号的判定放在常量层

`constants.ts` 已有 `taskStatusTone`（7 态归一）。新增 `taskResultVisual(status)` 返回四档：`success` / `failed` / `spin` / `text`。映射：

| tone | 结果列 |
| --- | --- |
| success | ✅ |
| failed | ❌ |
| running / paused | 动效 Loading 圆圈 |
| pending / interrupted / cancelled | 文字（待执行 / 已中断 / 任务取消） |

把判定抽成函数而不是在模板里写 `v-if` 链：一是能单测，二是 `TaskStatsStrip` 等其它位置将来要复用时不必重写口径。

## D2 动效用 CSS 圆圈，不引新依赖

- 圆圈：`inline-size/block-size: --px-16`，`border: --size-stroke-base`，`border-top-color` 用 `--c-ai`，`border-radius: 50%`，`animation: task-result-spin var(--app-duration-slow) linear infinite`。
- `@keyframes` 只写 `to { transform: rotate(360deg) }`。
- `prefers-reduced-motion: reduce` 下 `animation: none`，圆圈保留（形状本身仍是状态提示）。
- 备选（否决）：用 Element Plus 的 `v-loading` 或图标库。否决理由：为一个小圆圈引组件/图标包，既有门禁也不允许新增图标依赖。

## D3 编排标签复用 ControlChip

`ControlChip variant="type" tone="neutral"` 就是平台的标签形态，不必新造。文案走既有 `orchestrationLabel`（`SOP` / `目标` / `团队`），官方键 `sop` / `goal` / `team` 放进 `AppTooltip`，既守住 spec 的中文口径，又满足「用官方 key 标识」的诉求。

## D4 可读性

符号外层 `role="img"` + `aria-label="<真实状态文案>"`，并外套 `AppTooltip` 给同样的文案；MUST NOT 用原生 `title`（弹层基线门禁禁止原生 title 增长）。

## 风险

- [✅/❌ 在深色或弱对比环境下看不清] → 符号本身带颜色（Emoji 自带），旁边仍有悬停文案；不额外上色。
- [动效被误认为「卡住」] → 只有执行中与暂停会出现，且悬停写明状态；减少动效偏好下静止。
- [列宽变化] → 结果列从 120 收到 90；编排列按标签宽度 100。总宽比删列前仍更窄。
