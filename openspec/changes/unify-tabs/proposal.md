## Why

页签仍有 3 份实现：报告查看器用 `FilterTabs`，知识库与串口日志各自维护 `KsPanelTabs` / `SerialLogTabs`，两份实现逐字重复。需要把页签收进控件池，消除 6 个私有类。

## What Changes

- `FilterTabs` 增加 `variant="boxed"`（方角、2px 描边、2px 投影、heavy 字号）与 `accent` 属性（激活底色/焦点色）。
- 知识库、串口日志改用 `FilterTabs variant="boxed"`，删除 `KsPanelTabs.vue` / `SerialLogTabs.vue` 及 `ks-*` / `sl-*` 样式。
- 报告查看器保留 `FilterTabs variant="solid"`，只保留 `rv-tabs` 的下边距布局类。
- 看板补页签三 variant 样例，补 FilterTabs 单测。

## Capabilities

### New Capabilities

- `frontend-tabs`: 页签统一使用 `FilterTabs` 的 default / solid / boxed 三个 variant。

### Modified Capabilities

无。

## Impact

- `shared/components/FilterTabs.vue`、知识库 `index.vue`、串口日志 `index.vue`、串口页测试。
- 删除 `KsPanelTabs.vue`、`SerialLogTabs.vue`。
- 不改数据、接口与页签行为。
