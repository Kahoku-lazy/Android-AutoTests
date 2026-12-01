## ADDED Requirements

### Requirement: Task list page opts into the platform card font via a page-level switch

`/tasks` 页面根节点 MUST 带 `task-font-pilot` 作用域类。该作用域 MUST 只做三件事：把 `--app-font` 指向平台卡片字体令牌 `var(--app-font-card)`、把 `--el-font-family` 指向 `var(--app-font)`、声明 `font-synthesis: none`。

卡片字体族与其字体文件 MUST 由平台共享层提供（`shared/styles/card-fonts.css` + `--font-card*` 令牌：`TaskPilotLatin` / `TaskPilotNaipao` / `TaskPilotChinese`），试点样式 MUST NOT 自带 `@font-face`，MUST NOT 另建第二套字体栈。

试点 MUST NOT 改变任何字号令牌或组件字号：页内每个文本节点的计算字号 MUST 与启用前一致（`--app-size-*` 刻度不变）。

试点作用域 MUST 保持 `font-synthesis: none`：700 / 800 等无真字形的字重 MUST 回落到真字形，MUST NOT 由浏览器合成伪粗体。唯一例外是 KPI 卡片的标签（总任务 / 执行完成 / 成功率 / 执行中 / 失效任务）：该处 MUST 为 `--app-size-lg`（20px）、字重 700，并允许 `font-synthesis: weight`；KPI 主数值 MUST 保持 `--app-size-2xl`（32px），KPI 备注 MUST 为 `--app-size-md`（16px）。

字体只在 `/tasks` 生效：其它路由的字体栈 MUST 保持平台默认（`--app-font`），不受试点影响。

#### Scenario: Only the task list page changes font

- **WHEN** 依次打开 `/tasks` 与 `/dashboard`，分别读取页面标题的计算 `font-family`
- **THEN** `/tasks` 的字体栈以 `TaskPilotLatin` / `TaskPilotNaipao` / `TaskPilotChinese` 开头
- **AND** `/dashboard` 的字体栈仍以 `HarmonyOS Sans SC` 开头

#### Scenario: Type scale is untouched by the pilot

- **WHEN** 在启用前后对 `/tasks` 的可见文本节点采集计算字号
- **THEN** 两次的字号集合完全一致（12 / 14 / 16 / 32 等档位不变）
- **AND** 页面布局不出现列截断或换行变化

#### Scenario: No synthetic bold on the pilot page

- **WHEN** 在 `/tasks` 上检查 `font-weight: 700` 与 `800` 的文本节点
- **THEN** 除 KPI 标签外，其 `font-synthesis` 计算值为 `none`
- **AND** 这些节点渲染的是真字形，笔画不出现合成加粗的粘连

#### Scenario: KPI strip sizes follow the owner's spec

- **WHEN** 打开 `/tasks` 读取顶部统计卡片的计算样式
- **THEN** 标签为 20px / 700，允许合成加粗
- **AND** 主数值为 32px（字号不变）
- **AND** 备注为 16px

#### Scenario: Pilot fonts come from the shared card font layer

- **WHEN** 检查 `/tasks` 上实际生效的 `@font-face` 来源
- **THEN** 字体由 `shared/styles/card-fonts.css` 声明的三款家族提供
- **AND** 试点样式文件内不出现 `@font-face`
- **AND** 请求命中本站 `/fonts/tasks-pilot/*.woff2`，断网后仍正常渲染
