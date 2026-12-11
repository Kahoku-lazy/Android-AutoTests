## Why

「报告」页签现在是三层可折叠的工具卡：子目标 → 角色 → 卡片，默认全收起。要看一次失败，得点三层、滚半天，而且**看不到模型点在哪里**——截图是原图，坐标只躺在折叠起来的入参 JSON 里。

审阅确认的版式（原型 `temps/report-frame-grid-proto.html`）：三列——第一列子目标（步骤名）、第二列执行/验收、第三列截图帧网格，帧上直接标出点按位置与滑动方向。

## What Changes

- 「报告」页签改为三列：子目标列（编号 + 步骤名 + 帧数）、执行/验收切换列（档内帧数）、帧网格列（宽屏 6 列，1500/1100/820 逐级降 4/3/2）。
- 每帧四行：意图（该动作前一句模型文字 + 工具名）→ 截图 → 输出（`点 (x, y)` / `滑 (a,b) → (c,d)` / `键 home` / 无按键）→ Think 摘要；帧底两个工具 chip。
- 截图增加 SVG 标注层：点按画红点 + 圆环；滑动画起点实心点 + 虚线箭头指向终点；右上「标注」开关可整体关闭。
- 验收帧单独一档：虚线边框 + 「验收」角标 + 断言原文 + 结论；**不画框**（报告里没有 bbox）。
- 帧与动作配对规则：每个动作取它**前一张**干净截图（`adb_screenshot`，没有才退 `adb_screenshot_grid`），截图随视口进入才拉取。
- 删除原三层折叠结构、`StepCard` 组件与随之无用的样式。

## 关联文档

原型：`temps/report-frame-grid-proto.html`（审阅通过）。依据：`openspec/specs/report-document-viewer/spec.md`；参考产物 `openspec/changes/archive/2026-09-20-add-annotated-e2e-step-report`（同一套标注语义）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`：报告区由「三层折叠、默认收起」改为「三列 + 帧网格、默认展开」；新增帧标注口径；截图按需加载的场景改到帧上。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（模块） | `viewer/frames.ts`（新增，配对与标注几何）、`viewer/FrameCard.vue`（新增）、`viewer/ReportFrames.vue`（新增三列壳）、`viewer/index.vue`（替换报告页签）、`viewer/index.style.css`（删旧样式）、删除 `viewer/StepCard.vue` |
| API / DB | 不变。全部数据来自既有 `report` 分段与 `/media/{key}/` |
| 性能 | 帧数 = 截图数（本机样本 23 执行 + 5 验收）；图片按视口懒加载，不看的不请求 |
| 测试 | `frontend/tests/report-generator` 补 `frames.ts` 配对与标注纯函数用例 |
