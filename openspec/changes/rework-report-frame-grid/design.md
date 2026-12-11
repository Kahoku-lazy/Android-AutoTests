## 背景

报告文档已经能给到全部素材：`phases[].blocks[].items[]`（角色与顺序）、`items[].step`（步骤号）、`steps[].tool/input/output/images`（工具、坐标、截图）。这次只换呈现，不改接口与数据结构。

## D1 配对规则：动作取它前面那张截图

一次交互是「截图 → 想 → 点 → 截图核对」。动作步骤本身不带图，所以：

- 对每个非截图动作，向前找**同一角色块**里最近的一张 `adb_screenshot`；块内没有才退到 `adb_screenshot_grid`（带网格的图，噪但不空）。
- 多个动作共用同一张截图时**不合并**：它们是两次不同的点击，各自成帧（原型里 04/05 就是同一屏的两次点按）。
- `GenerateStructuredOutput` 不算动作（那是交卷/断言），不生成执行帧，只用于取验收断言。

## D2 标注几何

统一用 `viewBox="0 0 100 100"` + `preserveAspectRatio="none"` 叠加：直接把归一化坐标乘 100 当坐标，与截图宽高无关。

- 点按：实心点 r=2.6 + 外圈 r=5.4。
- 滑动：起点实心点、终点外圈、`marker-end` 箭头。
- 颜色用 `--app-status-danger-text`（既有状态色），不新增令牌。开关关掉时整层 `display:none`。

## D3 懒加载

`FrameCard` 用 `IntersectionObserver`：进入视口才调 `urlFor(key)` 把 blob URL 赋给 `<img src>`。未进入视口的帧不请求媒体接口，符合「截图按需加载」；组件卸载时断开 observer。

## D4 拆分与体积

`index.vue` 已 500 行（体积门禁 <500）。拆成：

- `frames.ts`：纯函数（配对、标注、输出文案），可单测；
- `FrameCard.vue`：单帧（懒加载 + 标注 + 四行文案）；
- `ReportFrames.vue`：三列壳（子目标列、执行/验收列、网格、图例、标注开关）；
- `index.vue` 只留 `<ReportFrames>` 与既有页签/媒体/缩放胶水。

`StepCard.vue` 只被旧报告页签使用，删除；对应 `.rv-card*` 样式随之消失。

## D5 复用既有件

- 子目标编号沿用 `OrdinalMark`（手绘 SVG 两位数字，主 spec 要求），不新画序号。
- 提示与空态沿用 `.rv-hint` 与 `EmptyState`/`ErrorState` 的既有样式口径。
- 缩放沿用页面既有的 `.rv-zoom` 覆盖层，不新做查看器。

## 风险

- [帧数多导致首屏请求暴涨] → 懒加载 + 网格按列宽渲染，只有可视区内的帧会请求。
- [同一截图重复出现] → 这是真实交互（同一屏连点两处），保留比合并更诚实。
- [验收没有 bbox 却想画框] → 明确不画，写进 spec；将来自证 bbox 再另开变更。
- [删除 StepCard 影响其它页签] → 已确认只有报告页签引用；轨迹页签用 `rv-call`/`rv-code`。
