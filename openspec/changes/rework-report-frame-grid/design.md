## 背景

报告文档已经能给到全部素材：`phases[].blocks[].items[]`（角色与顺序）、`items[].step`（步骤号）、`steps[].tool/input/output/images`（工具、坐标、截图）。本次不动接口与数据结构。

## D1 报告页签保留，不替换

三层折叠是读报告的入口（子目标 → 角色 → 工具卡），保留原行为。为了 `index.vue` 不超过 500 行体积门禁，把这段折叠结构整体搬进 `ReportTree.vue`：`openPhases` / `openRoles` / `StepCard` 一起搬，DOM 与类名不变，行为零变化。

## D2 新增「截图」页签

页签顺序：报告 / **截图** / 概览 / 阶段 / 事件流 / 原始记录。截图页签三列：

- 第一列子目标（编号 + 名称 + 帧数），点击切换；
- 第二列执行/验收（档内帧数），点击切换；
- 第三列截图墙（宽屏 6 列，1500/1100/900 逐级降 4/3/2）。

墙上的每格只有截图 + 一句意图标题（便于扫读），**不再塞输出与 Think**——那些在详情里。

## D3 点开截图看详情

`FrameCard` 是按钮，点击 `aria-label="打开截图：…"`，打开 `FrameDetail`：

- 左：大图（归一化标注按比例缩放，点/箭头线宽按图像尺寸换算到 viewBox 100）；
- 右：工具 chip、意图、输出（或验收断言）、Think（或结论）。
- Esc / 点遮罩 / 关闭键关闭；`role="dialog" aria-modal="true"`。

## D4 配对与标注规则（不变）

- 动作取它前面那张干净截图（`adb_screenshot`，块内没有才退 `adb_screenshot_grid`）；`GenerateStructuredOutput` 不算执行帧。
- tap 归一化点、swipe 起终点 + 虚线箭头；标注只读、`pointer-events: none`。
- 验收帧：绿色语义边框 + 「验收」角标，不画断言框。

## D5 懒加载

`FrameCard` 用 `IntersectionObserver`，进入视口才请求媒体；`FrameDetail` 打开时直接请求（用户已明确要看）。

## 风险

- [报告页签搬到子组件后行为变化] → DOM/类名/状态全搬，`report-viewer.spec.ts` 保留原折叠用例作回归。
- [截图墙帧多导致请求暴涨] → 懒加载 + 详情才请求大图。
- [轨迹页签缺失] → 现状代码没有轨迹页签入口（`view === 'trace'` 不可达），本次不动，属既有漂移。
