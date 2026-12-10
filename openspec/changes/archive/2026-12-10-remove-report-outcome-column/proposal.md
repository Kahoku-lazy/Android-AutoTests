## Why

报告台账的「结果摘要」列是拼接出来的混合信息：SOP 行显示通过/失败标识 + 设备 + 耗时，智能体行显示首条消息文案。实际浏览时这一列被截断成省略号（见截图），既读不全，又把首屏宽度挪给了低价值内容——台账真正要回答的是「谁、哪条链路、什么时候、能不能打开」。同一行的来源、用例/助手、关联、生成时间已经足够定位。

## What Changes

- 前端删除报告台账的「结果摘要」列及其渲染件：`TABLE_COLUMNS` 去掉 `outcome` 项，`index.vue` 去掉 `#cell-outcome` 模板，`helpers/report-row.ts` 去掉 `outcomeText`，样式去掉 `.report-outcome` / `.report-status-cell`。
- 随之删除不再被任何地方使用的 `sopStatusLabel` / `sopStatusTone` 两个常量（只服务于该列）。
- 列集合收敛为五列：来源、用例 / 助手、关联、生成时间、操作。
- **不改接口**：`GET /api/reports/` 的 `items` 仍返回 `summary`、`device`、`duration`、`status`，本次只改展示。
- 同步调整在途变更 `rework-ai-task-zone-workbench` 中「列与打开方式不变」的表述，避免与新列集合冲突。

## Capabilities

### Modified Capabilities

- `report-ai-task-list`: 台账列集合固定为五列，不再展示结果摘要。

## Impact

| 面 | 影响 |
|---|---|
| 前端 | `report-generator` 的 `constants.ts`、`index.vue`、`index.style.css`、`helpers/report-row.ts` 与两个 P0 用例 |
| 接口 | 无 |
| 数据 | 无 |

## 关联文档

来源：需求方 2026-12-10 截图确认「结果摘要这列不需要」。
