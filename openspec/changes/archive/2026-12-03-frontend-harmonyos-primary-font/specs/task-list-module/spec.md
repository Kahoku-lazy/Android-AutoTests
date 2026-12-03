## MODIFIED Requirements

### Requirement: Task list page opts into the platform card font via a page-level switch

全局默认字体为鸿蒙黑体（首族 `HarmonyOS Sans SC`，见 `frontend-l0-design-tokens`），`/tasks` 页面根节点 MUST 继续带 `task-font-pilot` 作用域类以保留历史标记，但该作用域 MUST 只做两件事：把 `--app-font` 指向 `var(--app-font-card)`、把 `--el-font-family` 指向 `var(--app-font)`。二者与全局默认同值，该作用域 MUST 是 no-op，MUST NOT 再声明 `font-synthesis: none`。

卡片字体族与其字体文件 MUST 由平台共享层提供（`shared/styles/card-fonts.css` + `--font-card*` 令牌：`TaskPilotLatin` / `TaskPilotNaipao` / `TaskPilotChinese`）。其中卡片标题 MUST 取装饰位 `--font-hand`（手写体：中文 `TaskPilotChinese` / 拉丁 `TaskPilotNaipao`），卡片正文 MUST 首选 `HarmonyOS Sans SC`，卡片大数字 MUST 以 `TaskPilotLatin`（Cabin Sketch）打头后回落到鸿蒙。试点样式 MUST NOT 自带 `@font-face`，MUST NOT 另建第二套字体栈。

字号 MUST 跟随全局三档刻度（正文 20px / 标题 24px / 状态与小标签 16px），试点 MUST NOT 为页面单独放大或缩小任何文本。

字重 MUST 走全局 `font-synthesis: weight`：鸿蒙的 400 / 600 / 700 由真字重渲染，800 等无真字形的字重允许由浏览器合成加粗，MUST NOT 在该页局部关闭。KPI 卡片的标签 MUST 为 `--app-size-lg`（20px）、字重 700；KPI 主数值 MUST 保持 `--app-size-2xl`（32px），KPI 备注 MUST 为 `--app-size-md`（16px）。

#### Scenario: Only the task list page changes font

- **WHEN** 依次打开 `/tasks` 与 `/dashboard`，分别读取页面标题与正文的计算 `font-family`
- **THEN** 两页字体栈均以 `HarmonyOS Sans SC` 开头（鸿蒙已是全局默认，不再只作用于兜底）
- **AND** 两页回退链均含 `PingFang SC` 与系统黑体栈

#### Scenario: Type scale is untouched by the pilot

- **WHEN** 在 `/tasks` 上读取页面标题、表格正文与表格列头的计算字号
- **THEN** 依次为 24px / 20px / 16px（全局三档刻度，试点未单独覆盖字号）
- **AND** 页面不存在只为该页生效的字号覆盖

#### Scenario: No synthetic bold on the pilot page

- **WHEN** 在 `/tasks` 上检查 `font-weight: 700` 与 `800` 的文本节点
- **THEN** 其 `font-synthesis` 计算值为 `weight`，与全站口径一致（不局部设为 `none`）
- **AND** 700 文本由 `HarmonyOS Sans SC` 的 Bold 真字重渲染，不依赖合成加粗
- **AND** 不存在局部关闭合成加粗的作用域

#### Scenario: KPI strip sizes follow the owner's spec

- **WHEN** 打开 `/tasks` 读取顶部统计卡片的计算样式
- **THEN** 标签为 20px / 700
- **AND** 主数值为 32px（字号不变）
- **AND** 备注为 16px

#### Scenario: Pilot fonts come from the shared card font layer

- **WHEN** 检查 `/tasks` 上卡片标题实际生效的 `@font-face` 来源
- **THEN** 卡片标题的字体由 `shared/styles/card-fonts.css` 声明的三款家族提供
- **AND** 试点样式文件内不出现 `@font-face`
- **AND** 请求命中本站 `/fonts/tasks-pilot/*.woff2`，断网后仍正常渲染

#### Scenario: Table body renders in the platform harmony font

- **WHEN** 读取 `/tasks` 表格正文单元格与列头的计算 `font-family`
- **THEN** 首族均为 `HarmonyOS Sans SC`
- **AND** 不使用手写体家族（`TaskPilotNaipao` / `TaskPilotChinese`）
