## MODIFIED Requirements

### Requirement: Single pagination implementation

L4 分页 MUST 由共享 `usePagination` composable 提供（`currentPage` / `totalPages` / `pagedItems` / `goPage` / `setPageSize` / `PAGE_SIZE_OPTIONS`）；页面 SHALL NOT 自建分页状态机（自算 `totalPages`、自写 `goPage` / `setPageSize`）。分页选项集 MUST 来自模块 `constants.ts`，SHALL NOT 在页面内联或本地重复定义。固定每页行数的页面 MAY 只登记单一取值，但选项集与其默认值仍 MUST 来自模块 `constants.ts`。数据源缩小导致总页数减少时，composable MUST 自动把 `currentPage` 夹取到有效范围（`1 ≤ currentPage ≤ totalPages`），MUST NOT 让 `pagedItems` 落在空页；页面 MAY 额外在筛选 / 搜索变化时显式回到第 1 页。

分页控件 MUST 让用户读到「第 X / Y 页 · 共 N 条」与"上一页 / 下一页"这两个语义。该文案 MAY 以文字直接呈现，MAY 以图标键呈现——以图标呈现时，两个键 MUST 各带 `aria-label` 与 `title` 承载可读文案，图标 MUST 用已登记的图标来源（如 `lucide` 的 `chevron-left` / `chevron-right`），且键的可点区域 MUST 不小于 34×34px。

#### Scenario: Paginated lists use the shared composable

- **WHEN** 列表需要分页
- **THEN** 页面取用 `usePagination` 的返回值驱动分页
- **AND** 分页控件让用户读到「第 X / Y 页 · 共 N 条」与「上一页 / 下一页」的语义——文字或图标 + 可访问名称皆可
- **AND** 不出现页面内自建的 `totalPages` / `goPage` 实现

#### Scenario: Icon-only pager keeps an accessible name

- **WHEN** 分页以图标键呈现
- **THEN** 两个键分别为 `aria-label="上一页"` 与 `aria-label="下一页"`，并各带同名 `title`
- **AND** 键的可点区域不小于 34×34px，首/末页置灰但不隐藏
- **AND** 页码文案与两个键同组、基线对齐

#### Scenario: Page size options come from a single source

- **WHEN** 检查报告列表的每页行数选项
- **THEN** 取值来自 `report-generator/constants.ts` 的 `PAGE_SIZE_OPTIONS`
- **AND** 该模块内不存在内联或被本地重新声明的选项集

#### Scenario: Registered exception does not multiply

- **WHEN** 检查全仓分页实现
- **THEN** 唯一实现是 `shared/composables/usePagination.ts`，消费方为 `device-pool`、`report-generator/index` 与 `case-manager`
- **AND** 唯一的登记例外（已删除的 `report-generator/ReportDetail.vue` 手写分页）已于 2026-09-15 退役并随页面删除，全仓 SHALL NOT 重新引入自算 `totalPages` / 自写 `goPage` 的状态机

#### Scenario: Fixed page size still comes from module constants

- **WHEN** 某模块的表格固定单一每页行数且不渲染「显示行数」选择器
- **THEN** 其 `PAGE_SIZE_OPTIONS` 只登记单一取值，该取值与默认行数相等，且两者均声明在该模块的 `constants.ts`

#### Scenario: Shrinking source never leaves an empty page

- **WHEN** 用户停在第 3 页时切换筛选条件，使结果集只剩 1 页
- **THEN** `currentPage` 自动落到有效范围（第 1 页），表格 MUST NOT 显示空页
- **AND** 该夹取行为由共享 `usePagination` 承担，消费方无需各写一遍

### Requirement: Tables draw no visible grid lines

表格纸面 MUST NOT 呈现可见的行网格线与列网格线：模块色 SHALL NOT 用于行分隔线或列分隔线；系统 SHALL NOT 出现「以白色或近白色令牌（如 `--app-border-light`、`--color-white`）作为可见边框色」的声明。确需保留 1px 占位时 MUST 写作 `transparent` 并注明意图。表头排版 MUST 由全局与共享皮肤定义：字号默认 **16px**（`--app-size-md`）、单行不折（`nowrap` 落在 `th .cell`）；字重与大小写变换沿用共享皮肤既有定义。模块 SHALL NOT 覆写表头字号——**除非该页已在「表头字号例外页清单」中登记**：登记页 MAY 把表头字号提到 **20px**（`--app-size-sm`），并 MUST 同时保持居中、单行不折与 emoji 图标。当前登记页为 `/ops/users` 与 `/ops/model-configs`，其余页面 MUST 保持 16px。

#### Scenario: No module-specific separators

- **WHEN** 打开 `/devices` 表格视图与 `/reports` 列表
- **THEN** 两者都不出现彩色行分隔线或列分隔线
- **AND** 表格观感差异仅来自表纸强调色（`--c-device` / `--c-report`）与状态标识

#### Scenario: Header typography is single-sourced

- **WHEN** 比较 `/devices`、`/bugs`、`/reports` 与 `/cases` 的表格表头计算样式
- **THEN** 四页字号一致为 16px，字重与大小写变换一致
- **AND** 每个表头单行显示，不因字号变化折行
- **AND** 不存在未登记页的模块私有表头字号覆盖

#### Scenario: Registered exception pages use 20px

- **WHEN** 测量 `/ops/users` 与 `/ops/model-configs` 的表头计算样式
- **THEN** 字号为 20px，表头居中、字重取常规档、每列带图标且单行不折
- **AND** 两页之外不存在 20px 的表头

#### Scenario: White is never a visible border color

- **WHEN** 检索全仓表格样式中的边框色声明
- **THEN** 不存在以 `--app-border-light` 或 `--color-white` 作为可见行线/列线颜色的声明
- **AND** 保留占位的声明写作 `transparent` 并带意图注释
