## Why

任务清单的操作列挤着两个文字键（「重新执行」「报告」），行高被字撑开、两键之间没有间距；创建时间挤在一格里只能靠省略号裁切；编排、种类、附件三列在一条 UI 自动化任务上是重复信息（工作流名已经说明了编排与种类，附件名对用户没有可决策价值），把表格撑得很宽。

## What Changes

- 操作列改为**图标键**：「重新执行」蓝色系、「报告」绿色系，两者之间留间距；图标键带可读名（`aria-label` + 悬浮提示），文案不再出现在按钮上。
- 为控制条契约补两档色：`control-key--primary`（蓝）与 `control-key--success`（绿），颜色取平台既有彩笔令牌 `--color-blue-53-s53-fill-ui` / `--color-green-33-s46-fill-ui`，不新增色值。
- 创建列改两行：上「年-月-日」、下「时:分:秒」。
- 去掉「编排」「种类」「附件」三列：前端不渲染表头与单元格，接口字段继续返回，数据口径不变。

## 关联文档

依据：`openspec/specs/frontend-controls-consolidation/spec.md`（控制条单一皮肤，其中已写明列表页主操作键用 `control-key--primary`，但样式与清单里一直没有这一档）、`openspec/specs/ai-task-list/spec.md`（任务行内容与操作）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `frontend-controls-consolidation`：控制条按键补「主操作（蓝）」「成功（绿）」两档色，颜色引既有彩笔令牌。
- `ai-task-list`：操作列改图标键；创建时间分两行；去掉编排、种类、附件三列（设备列口径保留）。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（共享层） | `shared/styles/tokens.css`（`--comp-control-primary-*` / `-success-*`）、`shared/styles/controls.css`（两档色）、`tests/controls.manifest.json`（登记变体）、`views/DevControls.vue`（看板补两档） |
| 代码（模块） | `modules/task-list/components/TaskBoard.vue`（列集合、操作列、创建列、图标）、`helpers/task-card.ts`（创建时间拆分） |
| API / DB | 不变。`orchestration`、`kind`、`attachment_filename` 继续返回，只是不渲染 |
| 测试 | `tests/task-list/p0/task-card.spec.ts` 补时间拆分用例 |
