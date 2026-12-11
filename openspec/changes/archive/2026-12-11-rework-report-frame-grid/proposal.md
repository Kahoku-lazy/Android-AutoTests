## Why

上一版把「报告」页签整块换成了帧网格，审阅时被否：报告正文的三层折叠结构（子目标 → 角色 → 工具卡）是读报告的入口，不该被替换；帧网格与标注应当**另开一个页签**——点开截图再看意图、输出与 Think。

## What Changes

- 「报告」页签 **还原** 为原三层折叠结构（子目标 → 角色 → 工具卡，默认收起）。
- 新增 **「截图」页签**（排在报告之后）：三列——子目标、执行/验收、截图墙；截图带点按/滑动标注。
- 点任意截图 **弹出详情**：大图（带标注）+ 意图 / 输出 / Think / 工具；Esc 或点空白关闭。
- 验收帧在截图墙与详情里都用语义色边框 + 「验收」角标区分，**不画断言框**（无 bbox）。
- 截图仍按视口懒加载；标注可整体开关。
- 「阶段」信息并入报告页签的子目标标题行（`N 次调用 · M 个角色`），「阶段」页签下线。
- 「事件流」「原始记录」两个页签下线：记录文件与 `events` / `raw` 分段接口原样保留，只是不再在报告页展示。
- 为了不超过 500 行体积门禁，报告页签的折叠结构抽成 `ReportTree.vue`（内容与行为不变）。

## 关联文档

原型：`temps/report-frame-grid-proto.html`（审阅结论：报告页签保留原样，帧墙另开页签）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `report-document-viewer`：页签集合新增「截图」；新增截图页签与截图详情、帧标注、验收帧口径；截图按需加载的场景改到截图墙与详情上。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（模块） | 新增 `viewer/ReportTree.vue`（原报告页签折叠结构）、`viewer/frames.ts`、`viewer/FrameCard.vue`、`viewer/ReportFrames.vue`、`viewer/FrameDetail.vue`；`viewer/index.vue` 挂两个页签 |
| 边界 | 报告页签的 DOM 与交互与改动前一致（只是搬到子组件），截图页签为纯新增 |
| API / DB | 不变 |
| 测试 | `tests/report-generator/p0` 覆盖：报告折叠展开、截图页签帧墙、点开详情 |
