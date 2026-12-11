## ADDED Requirements

### Requirement: 任务清单支持勾选批量删除

任务清单 MUST 提供行勾选（首列复选框，支持全选当前页）与 `删除所选（N）` 动作。未勾选任何行时该动作 MUST 禁用；勾选后 MUST 先弹二次确认，确认文案 MUST 说明删除不可恢复。

前端 MUST 用一次请求 `POST /api/tasks/delete/` 提交所选任务 `ids`，响应 MUST 为标准信封 `{status, data}`，`data` MUST 含 `deleted` 与 `failed` 条数。批量删除 MUST 与单条删除语义一致：逐条只删除当前用户可见的任务，删除任务媒体，并对排队中的任务释放设备。删除失败的行 MUST 计入 `failed`，MUST NOT 中断其它行。

成功返回后前端 MUST 清空勾选、重新拉取任务与统计，并 MUST 让页码回到有效范围。部分失败时 MUST 提示成功与失败条数，MUST NOT 把失败行从列表里移除。

#### Scenario: 勾选两条任务删除

- **WHEN** 用户勾选两条任务并点「删除所选（2）」后确认
- **THEN** 两条任务从列表与数据库消失
- **AND** 统计卡的任务数同步减少，勾选状态清空

#### Scenario: 未勾选时禁用

- **WHEN** 列表有任务但未勾选
- **THEN** `删除所选（0）` 处于禁用态

#### Scenario: 不存在的任务被跳过

- **WHEN** 提交的 `ids` 里包含已删除或不属于当前用户的任务
- **THEN** 该条计入 `failed`
- **AND** 其它行照常删除，响应仍为成功信封

#### Scenario: 取消确认不删除

- **WHEN** 用户在二次确认弹窗里点取消
- **THEN** 不发起删除请求，勾选与列表保持原样
