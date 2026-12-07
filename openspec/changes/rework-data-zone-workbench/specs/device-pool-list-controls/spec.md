## REMOVED Requirements

### Requirement: Page size is fixed at seven and the size picker is gone

**Reason**: 固定 7 行在高视口浪费空间、在矮视口挤压表格；改为按视口在 7–12 行内自适应，仍不提供行数选择器。

**Migration**: 由下方「Page size adapts to the viewport between seven and twelve rows」承载；7 行成为下限而不是固定值，`constants.ts` 的行高常量仍为唯一来源。

## ADDED Requirements

### Requirement: Page size adapts to the viewport between seven and twelve rows

设备列表每页行数 SHALL 按当前视口可用高度在 **7–12 行**内自适应：可用高度装得下更多行就多显示，最少 MUST 保持 7 行。行数与行高 MUST 由模块 `constants.ts` 的行高常量与视口计算得出，SHALL NOT 在页面内联行数字面量。页面 MUST NOT 渲染「显示行数」一类的行数选择控件。视口高度变化导致行数变化时，页码 MUST 回到第 1 页；同一视口下翻页 MUST 保持行数不变。

#### Scenario: 高视口显示更多行

- **WHEN** 以 1440×1080 视口打开 `/devices`（工作区可容纳 12 行）
- **THEN** 表格每页呈现 12 行数据
- **AND** 底栏文案仍为「第 X / Y 页 · 共 N 台」

#### Scenario: 矮视口保住 7 行

- **WHEN** 以 1440×720 视口打开 `/devices`
- **THEN** 表格每页呈现 7 行数据
- **AND** 不出现「显示行数」按钮组或行数下拉

#### Scenario: 视口变化回到第 1 页

- **WHEN** 用户停在第 3 页时改变窗口高度使行数变化
- **THEN** 页码回到第 1 页
- **AND** 行数在新的 7–12 区间内

## MODIFIED Requirements

### Requirement: Pagination bar is permanent and split left/right

分页条 MUST 常驻显示于页面底栏（含只有 1 页或 0 台设备时）。分页文案 MUST 位于左侧，内容为「第 X / Y 页 · 共 N 台」；「上一页」「下一页」MUST 位于右侧。首页时「上一页」MUST 置灰不可用，末页时「下一页」MUST 置灰不可用；只有 1 页时两键 MUST 同时置灰但仍可见，SHALL NOT 隐藏整条分页条。置灰态 MUST 与可用态在视觉上可区分。

#### Scenario: First and last page disable the proper key

- **WHEN** 设备共 20 台、每页 7 行（3 页），用户停在第 1 页
- **THEN** 「上一页」置灰且点击无效果，「下一页」可用
- **AND** 文案为「第 1 / 3 页 · 共 20 台」

#### Scenario: Single page keeps the bar and disables both keys

- **WHEN** 设备只有 3 台（1 页）
- **THEN** 分页条仍然显示在底栏，文案为「第 1 / 1 页 · 共 3 台」
- **AND** 两个翻页键都置灰

#### Scenario: Empty list keeps the bar

- **WHEN** 没有任何设备（或筛选后无结果）
- **THEN** 分页条仍然显示「第 1 / 1 页 · 共 0 台」，两键置灰

### Requirement: Status filter is a dropdown with counts

状态筛选 MUST 是下拉控件（不是并排的 Tab 按钮组），选项 MUST 为「全部设备 / 在线 / 使用中」且各自带有当前条数。控件位置 MUST 在工具带内、状态计数条的右侧；分页控件 MUST NOT 与它同处一行（分页见底栏）。切换选项 MUST 只改变表格呈现的行并回到第 1 页；选项集合与其标签 MUST 来自模块 `constants.ts`。

#### Scenario: Dropdown sits right of the page text

- **WHEN** 打开 `/devices`
- **THEN** 工具带左侧是「在线 / 使用中 / 离线」计数，计数右侧是下拉筛选
- **AND** 默认显示「全部设备」及其条数

#### Scenario: Switching the filter scopes rows and resets page

- **WHEN** 用户停在第 2 页，把筛选从「全部设备」切到「在线」
- **THEN** 表格只显示在线设备，页码回到第 1 页
- **AND** 筛选计数与当前设备数据一致

### Requirement: 控制条的筛选与搜索是输入件皮肤

设备管理页工具带里的状态筛选下拉与名称搜索框 MUST 呈现为输入件，不得套用按键皮肤：MUST NOT 带硬偏移影，字重 MUST 为常规（不是按键的粗字），圆角 MUST 取输入框刻度 `--app-radius-sm`（`4px 8px`）。两件的底色 MUST 为 135° 斜向渐变填充，颜色浓度从 45% 过渡到 20%，色相 MUST 取模块色 `--c-device`（薄荷绿）并通过 `--comp-device-field-fill` 派生，MUST NOT 新增颜色原子或写字面量色值。边框 MUST 保留 `2px` 墨色以与主题输入框一致。hover 时边框 MUST 转为 `--c-dashboard`；focus 时 MUST 额外出现 `3px` 柠黄低浓度扩散环。页头的「局域网」「刷新」与底栏的「上一页」「下一页」MUST 继续走按键皮肤（墨边 + 硬偏移影 + 粗字）；位置从工具带移到页头 / 底栏，皮肤 MUST NOT 随之改变。

#### Scenario: 两个输入件不再是按键外观

- **WHEN** 打开 `/devices` 并观察工具带
- **THEN** 「全部设备 · N」下拉与搜索框都没有硬偏移影、字重为常规、圆角为 `4px 8px`
- **AND** 两件底色为从左上到右下的薄荷绿渐变，浓度由 45% 递减到 20%

#### Scenario: 输入件与按键一眼可分

- **WHEN** 同屏观察页头「刷新」键与工具带搜索框
- **THEN** 「刷新」键仍是墨边 + `2px` 硬影 + 粗字
- **AND** 搜索框无影、常规字重、带渐变填充

#### Scenario: hover 与 focus 沿用主题输入框语言

- **WHEN** 鼠标移到搜索框上
- **THEN** 边框转为柠黄 `--c-dashboard`，控件不位移、不加影
- **WHEN** 焦点进入搜索框
- **THEN** 除边框转柠黄外，外侧出现 `3px` 柠黄低浓度扩散环
