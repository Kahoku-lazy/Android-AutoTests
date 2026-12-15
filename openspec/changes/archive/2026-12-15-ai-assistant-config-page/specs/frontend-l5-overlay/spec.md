## MODIFIED Requirements

### Requirement: Overlay appearance converges into six fixed templates

系统 SHALL 把全部弹层外观收敛为六个模板：认证卡、窄表单弹窗、宽表单弹窗、提示弹窗、确认弹窗、侧滑详情。每个模板 MUST 固定容器、宽度、标题区、底部按钮集与关闭策略，模块 SHALL NOT 自定义这些外壳属性，只 MUST 提供内容与事件。弹层宽度 MUST 取自登记令牌：窄表单 `520`、宽表单 `960`、提示 `440`、确认 `440`、抽屉 `520` / `760`。同一业务面 MUST 对新建与编辑使用同一模板。助手的新建与编辑走独立 L2 配置页，不属于覆盖层模板。

#### Scenario: Narrow form template hosts single-record forms

- **WHEN** 新建或编辑工作流、项目、知识库模块、评测触发、检索设置、网络连接、关键词、串口端口
- **THEN** 使用窄表单模板，宽度为 `520`
- **AND** 底部默认是「取消 + 提交」，需要额外动作（删除、开始运行）时经模板的 footer slot 增补，按钮组件与尺寸不变

#### Scenario: Wide form template hosts multi-block forms

- **WHEN** 新建任务或编辑评测题
- **THEN** 使用宽表单模板，宽度为 `960`
- **AND** 内容区可滚动，底部按钮集与窄表单一致

#### Scenario: Notice template is read-only with a close action

- **WHEN** 展示登录错误或活动历史
- **THEN** 使用提示模板，宽度为 `440`
- **AND** 底部只有一个「关闭」类主按钮（错误提示可写「知道了」），可带同款次要动作（如「加载更多」），点遮罩可关闭

#### Scenario: Confirm template is visually identical in both renderers

- **WHEN** 对比纯文本确认（`ElMessageBox`）与带结构化正文的确认（`el-dialog`）
- **THEN** 两者宽度同为 `440`，标题字号、内边距、底部按钮尺寸与文案位置一致
- **AND** 用户无法从外观判断内部用了哪个渲染器

#### Scenario: Drawer template keeps the list visible

- **WHEN** 打开 BUG 详情、账号详情、用例行编辑、模型配置编辑或串口日志
- **THEN** 使用侧滑详情模板，宽度为 `520`（日志为 `760`）
- **AND** 底层列表保持可见，不出现全屏遮罩盖住整页

#### Scenario: Widths come from registered tokens

- **WHEN** 检索 `frontend/src` 中所有 `el-dialog` / `el-drawer` 的宽度声明
- **THEN** 只命中四个模板组件，取值只出现 `var(--comp-dialog-width-sm)` / `-md` / `-lg` 与 `var(--comp-drawer-width-md)` / `-lg`
- **AND** 模块与视图中不再出现 `width="420px"` / `"460px"` / `"480px"` / `"560px"` 这类弹层宽度字面量

### Requirement: Overlay chrome is owned by the platform, not by modules

弹层的容器、外观、按钮、遮罩与关闭策略 MUST 作为平台共享能力提供，唯一住在 `shared/components/patterns/` 与非阻塞层的 `AppTooltip`；模块 MUST 只提供标题、正文、字段、校验规则与按钮文案。模块 SHALL NOT 声明 `<el-dialog>` / `<el-drawer>` / `<el-tooltip>` 标签、弹层宽度或 `#footer` 结构，SHALL NOT 用 `:global(.el-dialog…)` / `:global(.el-drawer…)` 覆写皮肤。视觉真值 MUST 只在 `shared/styles/` 的令牌层与 `src/style.css` 的皮肤层出现。

#### Scenario: Module supplies copy, platform supplies chrome

- **WHEN** 新建项目、编辑工作流、新建任务三个弹窗并排对比
- **THEN** 三者的外壳、宽度档位、底部按钮与关闭策略完全一致
- **AND** 差异只出现在标题、字段与提交按钮文案上

#### Scenario: Module cannot declare a container

- **WHEN** 检索 `modules/**` 与 `views/**` 中的 `<el-dialog` / `<el-drawer` / `<el-tooltip`
- **THEN** 命中数为 `0`
- **AND** 模块只出现 `FormDialog` / `NoticeDialog` / `ConfirmDialog` / `DetailDrawer` / `AppTooltip`

#### Scenario: Theme values have one home

- **WHEN** 检查弹层相关的颜色、圆角、阴影、宽度声明
- **THEN** 它们只出现在 `shared/styles/tokens.css`（或 `tokens/{module}.css`）与 `src/style.css`
- **AND** 模块样式里只出现 `var(...)` 消费
