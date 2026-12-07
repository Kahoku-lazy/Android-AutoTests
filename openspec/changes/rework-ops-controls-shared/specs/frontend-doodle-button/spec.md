## MODIFIED Requirements

### Requirement: Skin scope is a registered carrier-page list

硬边按键皮肤 SHALL 只由「已登记承载点」承载，当前清单收窄为两处：侧栏「退出」键与设备检查器「历史快照抽屉」内的一键清空键。设备管理页的工具条、筛选、搜索与翻页 MUST NOT 再使用硬边皮肤，MUST 改由列表控制条契约（`control-*`）承担。新增承载点 MUST NOT 改变皮肤几何：唯一几何来源仍为侧栏「退出」按钮（2px 墨色实边、2px 近直角、零模糊偏移阴影 `2px 2px 0 0 var(--ink)`）。共享件 `FilterTabs` / `ErrorState` / `DoodleBtn` 与全局主题（`workbench-theme.css` / `style.css` / `tokens.css`）的默认皮肤 MUST NOT 因承载点增加而改变。系统 MUST NOT 把任一承载点的模块配色写入共享组件或全局主题。

#### Scenario: Other pages keep their previous button appearance

- **WHEN** 打开 `/ai-assistant/agents`、`/cases` 等**未登记**页面
- **THEN** 这些页面的按键几何与配色与变更前一致

#### Scenario: Registered carrier pages share one geometry

- **WHEN** 在浏览器测量设备检查器抽屉内「一键清空」按键与侧栏「退出」按键的计算样式（该键可用时）
- **THEN** 两者 `border-width` 均为 `2px`、`border-style` 均为 `solid`、四角 `border-radius` 均为 `2px`
- **AND** `box-shadow` 均为 `2px 2px 0 0` 加墨色且模糊半径为 `0`

#### Scenario: Shared components are not modified

- **WHEN** 检索本次变更对 `FilterTabs.vue`、`ErrorState.vue`、`DoodleBtn.vue`、`workbench-theme.css`、`style.css` 与 `tokens.css` 的差异
- **THEN** 六者均无改动，承载点的外观差异仅由各自的页面作用域选择器产生

### Requirement: Device-management control bar assigns tones by role

设备管理页（`/devices`）控制区 SHALL 走列表控制条契约，不再使用页面私有的硬边工具条键：命名动作键「局域网」MUST 为中性控制键（`control-key`），「刷新」MUST 为主操作键（`control-key--primary`，蓝底 + 青边 + 灰白硬影）；筛选与搜索 MUST 用 `control-select` / `control-search`（2px 描边、3px 直角、白底），MUST NOT 再套硬边几何，也 MUST NOT 套用分段控件的天蓝 / 柠黄二态底色。「上一页 / 下一页」MUST 为 `control-key--lg` 图标键，常驻并带可读名，禁用态 MUST 与可用态可区分。其余按键（表格操作列、弹窗、空错态重试、抽屉动作）SHALL 沿用各自既有语义底色，MUST NOT 被压成同一种底色。设备页 MUST NOT 再出现「显示行数」组或「表格 / 卡片」切换组。

#### Scenario: Named action buttons keep their assigned hues

- **WHEN** 查看设备管理页工具条
- **THEN** 「局域网」为中性控制键（白底 + 墨色描边、静息无影）
- **AND** 「刷新」为主操作键（蓝底 `--color-blue-82`、青边 `--color-teal-49`、灰白硬影 `--color-ink-79`）

#### Scenario: Filter dropdown and search adopt the hard-edge geometry

- **WHEN** 测量筛选下拉与搜索框的计算样式
- **THEN** 两者 `border-width` 为 `2px`、`border-style` 为 `solid`、四角 `border-radius` 为 `3px`、无位移阴影
- **AND** 两者的底色为白，不是分段控件的天蓝或柠黄

#### Scenario: Pagination keys stay visible and disabled state is distinct

- **WHEN** 设备只有 1 页
- **THEN** 「上一页」「下一页」仍然渲染，且均不可点击
- **AND** 置灰态为浅底 + 次级文字，且不绘制位移阴影

#### Scenario: Other keys keep semantic backgrounds

- **WHEN** 查看表格操作列、弹窗与空错态重试按键
- **THEN** 每个按键保留原有语义底色（危险 / 警告 / 主色 / 纸色），不被统一成同一颜色
