## RENAMED Requirements

- FROM: `### Requirement: 三张统计图横轴只覆盖近一周`
- TO: `### Requirement: 按日横轴只剩周图一张且只覆盖近一周`

## MODIFIED Requirements

### Requirement: 按日横轴只剩周图一张且只覆盖近一周

仪表盘按日取数的图表只剩块 02 的「每日用量与费用」一张，其横轴 MUST 为近 7 个自然日且含当天，标签格式 MUST 为 `MM/DD`，最后一个刻度 MUST 是当天日期，MUST NOT 多出未来日期，MUST NOT 取 7 天之前的数据。块 01 的横轴 MUST 为用户可见的用例库名称，块 03 的横轴 MUST 为工作流名称；这两块 MUST NOT 使用日期轴，也 MUST NOT 为对齐周图而补齐 7 个刻度。系统 MUST NOT 再出现第二张按日图表。

#### Scenario: 横轴为近七天

- **WHEN** 用户在某日打开仪表盘
- **THEN** 块 02 的周图横轴有 7 个 `MM/DD` 刻度，最后一个刻度为当天
- **AND** 不出现未来日期的刻度

#### Scenario: 只有周图用日期轴

- **WHEN** 用户查看块 01 与块 03 的横轴
- **THEN** 块 01 横轴为用例库名称、块 03 横轴为工作流名称
- **AND** 两块都不出现日期刻度

### Requirement: 仪表盘统计自动刷新

仪表盘在页面可见期间 MUST 每 30 秒静默刷新一次统计数据，刷新 MUST NOT 点亮「刷新」按钮的 loading，也 MUST NOT 让已展示的统计退回加载骨架。页面隐藏（`document.hidden` 为真）时 MUST NOT 发请求；页面重新可见时 MUST 立即刷新一次。离开仪表盘路由时 MUST 立即停止轮询并清理定时器与可见性监听，MUST NOT 在离开后继续请求；该判定 MUST NOT 依赖组件卸载（页面可能被 keep-alive 缓存而未卸载）。重新进入仪表盘时 MUST 恢复轮询并立即静默刷新一次。刷新失败时 MUST 保留上一次成功的数据，MUST NOT 把统计清零。

#### Scenario: 停留页面自动跟进用量

- **WHEN** 用户停留在仪表盘，且一次任务在页面打开之后产生新的 token 与费用
- **THEN** 最迟 30 秒后块 02 周图当天柱子与五张小卡的今日值出现新的数值，无需手动点击「刷新」

#### Scenario: 页面隐藏时暂停

- **WHEN** 仪表盘所在标签页被切到后台超过 30 秒
- **THEN** 期间不发起统计请求

#### Scenario: 回到页面立即刷新

- **WHEN** 标签页从后台切回仪表盘
- **THEN** 立即发起一次统计请求，不等待下一个 30 秒周期

#### Scenario: 卸载后不再请求

- **WHEN** 用户离开仪表盘路由
- **THEN** 轮询定时器被清理，之后不再发起统计请求

#### Scenario: 离开路由后不再请求（含 keep-alive 缓存）

- **WHEN** 用户离开仪表盘路由，而该页面被 keep-alive 缓存、组件并未卸载
- **THEN** 30 秒内不再出现 `GET /api/dashboard/stats/` 与 `GET /api/dashboard/activities/` 请求
- **AND** 缓存页不进入错误态，已展示的统计不被清零

#### Scenario: 重新进入仪表盘立即补拉

- **WHEN** 用户从其它页面回到仪表盘
- **THEN** 立即静默刷新一次，不等待下一个 30 秒周期
- **AND** 不出现加载骨架、不点亮「刷新」按钮的 loading

## REMOVED Requirements

### Requirement: 今日用量折线图按时间进度绘制

**Reason**: 「今日 Token 与费用」逐小时折线卡随块 02 收缩为「五张小卡 + 一张周图」一起移除，页面不再有逐小时曲线；该需求描述的位置、平滑曲线、悬停读数与 0–24 刻度全部失去作用对象。

**Migration**: 当日用量改由五张小卡的「今日」行承载（见 `dashboard-ai-usage` 的「AI 用量五张小卡」）。逐小时的 `charts.today_usage` 字段仍由统计接口返回，但前端不再渲染，契约不因此收回。
