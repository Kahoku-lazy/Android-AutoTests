# frontend-l5-overlay Specification

## Purpose
定义前端 L5 覆盖层的实现口径：阻塞型覆盖层统一由 Element Plus 提供，禁止浏览器原生对话框与自建 backdrop / modal，并界定非 modal 浮层的边界，防止同层双实现复发。

## Requirements

### Requirement: Blocking overlays are provided by Element Plus

系统 MUST 以 Element Plus 覆盖层组件（`el-dialog` / `el-drawer` / `ElMessageBox`）提供所有阻塞型覆盖层；SHALL NOT 自建 backdrop 或 modal（自绘全屏遮罩 + 手写 ESC / 焦点 / 滚动锁）。

#### Scenario: Error notice overlay on login shell

- **WHEN** 登录或注册流程需要向用户展示服务端错误浮层
- **THEN** 该浮层由 Element Plus 对话框组件渲染
- **AND** 页面 DOM 中不出现自绘全屏遮罩节点，也无需手写 ESC 监听

#### Scenario: Name input dialog in workflow shell

<!-- 场景名沿自变更前：workflow 工作台名称弹层已随页面流模块删除，本场景改为以用例管理「新建项目」弹层守住名称输入对话框契约 -->

- **WHEN** 用户在用例管理新建项目
- **THEN** 名称输入以 Element Plus 对话框呈现，按 Enter 提交、名称为空时不提交
- **AND** 全仓不存在自建 backdrop 的名称输入弹层（原 workflow 工作台弹层已随模块删除）

#### Scenario: Thumbnail enlargement preview

- **WHEN** 用户在任一列表或工作台点击缩略图
- **THEN** 放大预览由 Element Plus 对话框呈现
- **AND** 预览字段内容与关闭行为与改造前一致

### Requirement: No browser-native dialogs

系统 SHALL NOT 使用 `window.confirm` / `window.alert` / `window.prompt`；危险操作确认 MUST 经 Element Plus 确认框（`ElMessageBox.confirm`）或既有共享 `ConfirmButton` 呈现。

#### Scenario: Delete file or directory

- **WHEN** 用户在用例管理目录树删除文件或目录
- **THEN** 出现 Element Plus 确认框而非浏览器原生对话框
- **AND** 取消时数据不变，确定时执行删除并保持原提示文案

#### Scenario: Canvas destructive actions

<!-- 场景名沿自变更前：画布危险操作确认已随页面流模块删除，本场景改为守住「零残留实现」 -->

- **WHEN** 检索画布双击连线、Delete 删除选中节点、清空画布的确认实现
- **THEN** 命中数为 `0`（已随页面流模块删除）
- **AND** 平台其余危险操作确认仍经 Element Plus 确认框或共享 `ConfirmButton`

#### Scenario: Empty-canvas overwrite guard

<!-- 场景名沿自变更前：空画布覆盖确认已随页面流模块删除，本场景改为守住「零残留实现」 -->

- **WHEN** 检索「保存时画布为空、服务器已有节点」的覆盖确认实现
- **THEN** 命中数为 `0`（已随页面流模块删除）

### Requirement: Single implementation per overlay scenario

同一覆盖层场景 MUST 只保留一种实现；同层 SHALL NOT 同时存在 Element Plus 实现与自建实现。

#### Scenario: Image preview scenario convergence

- **WHEN** 审视全站图片或缩略图放大预览场景
- **THEN** 全部由 Element Plus 对话框实现
- **AND** 不再存在模块自建的遮罩版预览

### Requirement: Non-modal overlays are out of scope

右键菜单、画布内 canvas / svg 叠加层、光标锚定 popover MUST NOT 按本能力的 modal 口径改造，除非其引入自绘全屏遮罩并阻断交互。

#### Scenario: Canvas annotation layer preserved

- **WHEN** 组件在截图之上绘制边界框或圈选矩形
- **THEN** 该叠加层保持在流内 canvas / svg 实现
- **AND** 不被替换为对话框

#### Scenario: Context menu preserved

- **WHEN** 用户在目录树等元素上右键
- **THEN** 菜单仍为光标锚定的上下文菜单
- **AND** 不被替换为对话框

### Requirement: Overlay visibility binding follows state ownership

覆盖层的可见性绑定 MUST 按**状态归属**确定，同一情形 MUST 只用一种写法：状态由本组件持有的 `ref`，或由本模块 store 持有且关闭时只需写回时，MUST 使用 `v-model`（含 `v-model="store.x"`）；可见性由条件表达式派生、或关闭时需联动清理 / 通知父组件时，MUST 使用 `:model-value` + `@update:model-value`（或 `@close`）显式处理；跨页复用的薄封装 MUST NOT 自持可见性，只接收 `visible` prop 并 emit 领域事件（`cancel` / `confirm` / `close`）。

#### Scenario: Store-owned overlay uses v-model

- **WHEN** 弹层的可见性由本模块 store 的布尔字段持有，且关闭时无需额外清理
- **THEN** 模板使用 `v-model="store.<字段>"` 绑定
- **AND** 不出现 `:model-value="store.<字段>"` + `@update:model-value="(v) => (store.<字段> = v)"` 的纯写回展开

#### Scenario: Derived visibility keeps an explicit binding

- **WHEN** 弹层的可见性由条件表达式派生（如 `creatingKind === 'folder'`），或关闭时必须联动清理选中态 / 取消提交
- **THEN** 模板使用 `:model-value` + `@update:model-value` 显式处理关闭
- **AND** 该写法 MUST NOT 被改成 `v-model`

#### Scenario: Reusable overlay wrapper emits domain events

- **WHEN** 弹层被封装为可跨页复用的组件
- **THEN** 组件只接收 `visible` prop 并在关闭 / 取消 / 确认时 emit 领域事件（`cancel` / `confirm` / `close`）
- **AND** 组件自身不持有可见性状态，也不负责把 `false` 写回父级

### Requirement: Blocking overlay skins are symmetric

`el-dialog`、`el-drawer` 与 `ElMessage` 的全局皮肤 MUST 统一由 `style.css` 提供，使对话框、抽屉与提示条使用同一套纸面语言；模块 SHALL NOT 为抽屉、对话框或提示条各补私有皮肤。

`ElMessage` MUST 呈现为「纸片」：底色取 `--paper`、描边 `2.5px solid var(--ink)`、圆角取 `--app-radius-sm`、硬偏移影 `3px 3px 0 0 var(--ink)`（模糊半径必须为 0，MUST NOT 使用柔影）、内边距取 `--app-space-sm` / `--app-space-md`、字体取 `--app-font`、正文 `--app-size-sm` 且字重不小于 600。状态图标 MUST 跟随语义色：success → `--app-status-success`、error → `--color-red-46`、warning → `--c-ops`，MUST NOT 使用 Element Plus 出厂调色。

提示里的可点入口 MUST 用独立按钮承载并使用 `.el-message__action`（按钮语义 + 链接外观：墨字、`underline wavy var(--c-task)`、`--app-font-weight-heavy`、focus 时 `2px` 柠黄 outline）；MUST NOT 把整条提示包成一个按钮，因为那会让只读文案与可点入口在视觉上无法区分。

#### Scenario: Drawer shares the dialog paper language

- **WHEN** 在任一页面打开 `el-drawer`（如报告或页脚抽屉）
- **THEN** 抽屉的外观与 `el-dialog` 同源：近直角圆角与墨色描边来自 `style.css` 的全局皮肤
- **AND** 该模块的 `<style scoped>` 中没有为抽屉私写的边框 / 圆角 / 背景覆写

#### Scenario: Global skin is the single place for overlay chrome

- **WHEN** 检索全仓的 `.el-dialog` / `.el-drawer` 皮肤声明
- **THEN** 两者都命中 `frontend/src/style.css`
- **AND** 没有第二个文件重复声明抽屉或对话框的边框 / 圆角

#### Scenario: Toast renders as a paper slip

- **WHEN** 任一页面弹出 `ElMessage`
- **THEN** 其计算背景为纸面色、描边 2.5px 墨色、圆角 `4px 8px`
- **AND** `box-shadow` 为 `3px 3px 0 0` 墨色且模糊半径为 0
- **AND** 字体为全站等宽字体栈，正文 20px

#### Scenario: Action entry is a link, not the whole toast

- **WHEN** 平台助手提交任务成功并弹出「已提交，任务 N。去任务清单」
- **THEN** 只有「去任务清单」是一个按钮，带波浪下划线与 focus outline
- **AND** 「已提交，任务 N。」是纯文本，点击它不触发跳转

### Requirement: Overlay close policy follows input-bearing content

含可编辑输入或决策确认的弹层 MUST 关闭「点击遮罩关闭」（`el-dialog` / `el-drawer` 用 `:close-on-click-modal="false"`，`ElMessageBox` 用 `closeOnClickModal: false`），以防误触丢失未保存输入或误确认；纯展示 / 预览 / 只读列表选择的弹层 MUST 保持 Element Plus 默认（点遮罩即可关闭），SHALL NOT 一律写死某一种。内容持有本地状态且每次打开必须重置的弹层 SHALL 使用 `destroy-on-close`。编辑态的侧滑详情（如逐行编辑用例、编辑模型配置）MUST 与表单弹窗同口径关闭遮罩点击，只读态详情 MUST 保持可点遮罩关闭。

#### Scenario: Input-bearing dialog requires explicit close

- **WHEN** 打开含输入控件的弹层（新建项目 / 新建原型 / 重命名 / 新建目录 / 新建任务 / 试卷编辑器 / 局域网连接 / 导入文档）
- **THEN** 点击遮罩不关闭弹层，必须点取消 / 关闭按钮或按 ESC
- **AND** 该弹层带 `:close-on-click-modal="false"`

#### Scenario: Read-only overlay stays dismissible

- **WHEN** 打开纯展示 / 预览 / 只读列表选择的弹层（缩略图放大、快照抽屉、知识预览、步骤截图预览、只读详情抽屉）
- **THEN** 点遮罩即可关闭（保持默认）

#### Scenario: Decision confirmation ignores mask clicks

- **WHEN** 打开删除、停用、注销、放弃草稿一类决策确认框
- **THEN** 点击遮罩不关闭确认框，必须点取消 / 确认按钮或按 ESC
- **AND** 该确认框由共享决策层设置 `closeOnClickModal: false`，调用方不得逐个设置

#### Scenario: Editing drawer does not close on mask click

- **WHEN** 在模型配置抽屉或用例行抽屉里改了字段后误点遮罩
- **THEN** 抽屉保持打开，改动仍在
- **AND** 该抽屉以编辑态渲染，关闭只接受取消 / 关闭按钮或逐字段确认

### Requirement: Store layer does not ask users via modal dialogs

Pinia store MUST NOT 直接调用 `ElMessageBox`（或等价模态确认）向用户询问决策；需要用户确认时 MUST 通过调用方传入的回调把决策交回 UI 层。非阻塞 `ElMessage`（Toast）提示不在本约束内。

#### Scenario: Empty-canvas overwrite confirmation is owned by the caller

- **WHEN** 保存时画布为空、服务器已有节点，且调用方要求确认覆盖
- **THEN** store 通过 `confirmEmptyOverwrite(remoteNodes)` 回调询问，弹窗由 UI 层实现
- **AND** 回调返回 `false`（用户取消）时不写入服务器数据

#### Scenario: No modal confirmation inside stores

- **WHEN** 检索 `frontend/src` 中所有 store 文件里的 `ElMessageBox`
- **THEN** 命中数为 0
- **AND** 需要确认的 store 分支都改为回调 / 返回值交给 UI 层

### Requirement: Input dialogs use registered paper skin tokens

含可编辑输入或危险确认的设备弹层（局域网连接、断开确认）MUST 继续由 Element Plus 对话框提供，其纸面描边、底色、硬阴影 MUST 引用 `tokens.css` 已登记令牌。系统 SHALL NOT 为「DialogForm」另建自绘 backdrop 或第二套 modal 实现。

#### Scenario: Network connect dialog stays Element Plus

- **WHEN** 用户在设备管理打开局域网连接
- **THEN** 弹层由 Element Plus 对话框渲染
- **AND** 页面 DOM 中不出现自绘全屏遮罩节点

#### Scenario: Dialog chrome colors come from tokens

- **WHEN** 检查该弹层外壳的边框与背景声明
- **THEN** 色值引用已登记令牌
- **AND** 不出现未登记的纯色字面量

### Requirement: Blocking overlays escape transformed ancestors

阻塞型覆盖层（`el-dialog` / `el-drawer`）的遮罩 MUST 覆盖整个视口；系统 SHALL NOT 让覆盖层因祖先元素的 `transform` / `translate` / `rotate` / `scale` 建立包含块而被困在局部容器内。当覆盖层的挂载点位于带 transform 的容器之内时，该覆盖层 MUST Teleport 到 `body`（`el-dialog` 的 `append-to-body`），以同时保住容器的手绘倾斜与遮罩的全视口覆盖。容器自身的倾斜 MUST NOT 通过删除 `transform` 来规避本问题。

#### Scenario: Login error overlay mask covers the viewport

- **WHEN** 登录失败触发服务端错误浮层，而挂载它的 `.meeting-doodle` 带 `transform: rotate(1.2deg)`
- **THEN** `.el-overlay` 的实测矩形等于视口（1440×900 @ 0,0），而不是便签卡外框（约 424×403 @ 822,215）
- **AND** 浮层内容相对视口居中，而非相对便签卡居中

#### Scenario: Mask click closes from anywhere on the page

- **WHEN** 错误浮层打开后，用户点击便签卡范围之外的遮罩区域
- **THEN** 浮层关闭并向父组件 emit `close`
- **AND** 纯展示浮层保持 Element Plus 默认的点遮罩关闭（不写 `close-on-click-modal="false"`）

#### Scenario: Tilted container keeps its hand-drawn look

- **WHEN** 修复后检查登录页便签卡
- **THEN** `.meeting-doodle` 仍声明 `transform: rotate(1.2deg)`，视觉与修复前一致
- **AND** 该 transform 处留有指向覆盖层包含块约束的登记注释

### Requirement: Overlays are classified on two independent axes

系统 SHALL 用两个正交轴描述任一覆盖层：**容器**由内容形态决定，**语义**由操作后果决定。容器 MUST 取且只取 `ElMessageBox`（纯文本决策，最多一个输入框）、`el-dialog`（不绑定单条记录的一次性内容：表单、确认、历史、预览、提示）、`el-drawer`（绑定单条记录的详情或编辑，需要保留列表上下文）三者之一；语义 MUST 取且只取 `decision`（决策浮层）与 `content`（内容浮层）两类，`decision` 浮层 MUST 再声明 `danger` / `warning` / `info` 三档后果等级。分类 SHALL NOT 使用把容器与语义混成一个类目的名称（如「表单弹窗」「详情抽屉」）作为判定依据，也 SHALL NOT 以模块名或业务名作为分类依据。

#### Scenario: Container is chosen by content shape

- **WHEN** 新增或审视任一覆盖层
- **THEN** 其容器只由内容形态判定：纯文本 + 至多一个输入框为 `ElMessageBox`，不绑定单条记录的表单 / 确认 / 历史 / 预览为 `el-dialog`，绑定单条记录的详情或编辑为 `el-drawer`
- **AND** 判定过程不引用模块名、业务名或既有实现

#### Scenario: Severity applies only to decision overlays

- **WHEN** 某覆盖层是表单、详情或只读内容
- **THEN** 它属于 `content` 语义，不声明后果等级
- **AND** 其主按钮是「提交」或「知道了」，外观取中性主按钮

#### Scenario: Every overlay is classifiable

- **WHEN** 清点 `frontend/src` 的全部弹层调用点
- **THEN** 每个调用点都能同时给出容器与语义两个取值
- **AND** 不存在只能归到「其它」或无法归类的弹层

### Requirement: Decision overlays declare a consequence level and render it consistently

所有决策浮层（`ElMessageBox.confirm`、`ElMessageBox.prompt`、以及正文带结构化内容因而用 `el-dialog` 承载的确认）MUST 声明后果等级，且只取三档：`danger` 表示不可恢复或会丢弃用户已产生的未保存内容；`warning` 表示可恢复但会改变他人可见状态或当前会话；`info` 表示无副作用。等级 MUST 同时决定三件事：提示图标（`danger` → `error`、`warning` → `warning`、`info` → `info`）、确认按钮外观（`danger` → 危险实心按钮、`warning` / `info` → 主按钮）、确认文案（`danger` MUST 用具体动作词如「删除」「注销」「退出登录」，SHALL NOT 用「确定」）。调用方 SHALL NOT 自行指定提示类型或确认按钮颜色。

#### Scenario: Deletion uses the danger treatment

- **WHEN** 用户删除对话、助手、工作流、项目、用例、模型、串口端口、关键词或设备
- **THEN** 确认框图标为 `error`
- **AND** 确认按钮为危险实心按钮
- **AND** 确认文案是「删除」这类具体动作词

#### Scenario: Reversible state change uses the warning treatment

- **WHEN** 用户停用 / 启用账号、授予或撤销运营身份、重置密码、关闭串口监听
- **THEN** 确认框图标为 `warning`
- **AND** 确认按钮为主按钮，不出现危险实心按钮

#### Scenario: Discarding unsaved content is danger

- **WHEN** 用户关闭含未保存改动的用例抽屉、离开未保存页面，或带未保存改动退出登录
- **THEN** 该决策的后果等级为 `danger`
- **AND** 文案点明改动会丢失

#### Scenario: Decision dialog with structured body follows the same rule

- **WHEN** 删除设备的确认需要展示设备名与影响说明，因而用 `el-dialog` 承载
- **THEN** 该浮层仍按 `danger` 等级渲染危险确认按钮
- **AND** 按钮尺寸、文案位置与 `ElMessageBox` 版本一致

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

### Requirement: MessageBox shares the dialog paper language

`ElMessageBox` MUST 与 `el-dialog` / `el-drawer` 使用同一套纸面语言，皮肤 MUST 统一声明在 `frontend/src/style.css`：底色取 `--comp-messagebox-bg`、描边取 `--comp-messagebox-border`、圆角取 `--comp-messagebox-radius`、硬偏移影取 `--comp-messagebox-shadow`、标题与正文分别取 `--comp-messagebox-title-ink` / `--comp-messagebox-body-ink`。确认框内的按钮 MUST 与模板组件共用同一套纸面按钮几何（描边宽度、圆角、硬偏移影、字重），MUST NOT 回落到 Element Plus 出厂按钮。上述令牌 MUST 在 `tokens.css` 以 `--comp-<组件>-<场景>` 命名并引用已登记颜色原子；模块 SHALL NOT 为确认框补私有皮肤，SHALL NOT 直接书写色值。

#### Scenario: Confirmation box renders as paper

- **WHEN** 打开任一 `ElMessageBox`
- **THEN** 计算背景为纸面色（`--color-lime-97`）、描边为墨色 1px、圆角为 `6px 10px 6px 10px`
- **AND** `box-shadow` 为 `4px 4px 0 0` 墨色且模糊半径为 `0`

#### Scenario: Confirmation buttons match the template buttons

- **WHEN** 对比确认框底部按钮与表单弹窗底部按钮
- **THEN** 两者的描边宽度、圆角、硬偏移影与字重一致
- **AND** 确认框按钮不再呈现 Element Plus 出厂的圆角与阴影

#### Scenario: Confirmation skin lives in one place

- **WHEN** 检索全仓的 `.el-message-box` 皮肤声明
- **THEN** 仅命中 `frontend/src/style.css`
- **AND** 模块 `<style>` 中没有为确认框私写的边框 / 圆角 / 背景覆写

### Requirement: Overlay shells and confirmations are single-sourced and gated

弹层外壳 MUST 只有一处实现：`el-dialog` / `el-drawer` 标签 MUST 只出现在 `shared/components/patterns/` 下的四个模板组件（`FormDialog` / `NoticeDialog` / `ConfirmDialog` / `DetailDrawer`）中，模块 MUST 通过模板组件开弹层；`ElMessageBox` 的直接引用 MUST 只出现在 `shared/components/patterns/confirm.ts`。`ConfirmButton` MUST 转调 `confirm.ts`，SHALL NOT 自持 `ElMessageBox` 选项。门禁 `npm run lint:overlay` MUST 在违反上述任一条时以非 0 退出，并报出文件与行号。

#### Scenario: Raw dialog tags live only in templates

- **WHEN** 检索 `frontend/src` 中 `<el-dialog` 与 `<el-drawer` 的出现位置
- **THEN** 只命中四个模板组件
- **AND** 模块、视图与 composable 中一处都没有

#### Scenario: MessageBox is referenced from one file

- **WHEN** 检索 `frontend/src` 中 `ElMessageBox` 的 import 与调用
- **THEN** 只命中 `shared/components/patterns/confirm.ts`
- **AND** `ConfirmButton` 与模块均不直接引用它

#### Scenario: Gate blocks a module-opened dialog

- **WHEN** 在某模块新增一处 `<el-dialog>` 或 `ElMessageBox.confirm(...)`
- **THEN** `npm run lint:overlay` 以非 0 退出并指出该文件与行号
- **AND** `python -m run check` 的 `overlay-usage` 项随之失败

#### Scenario: ConfirmButton routes through the shared layer

- **WHEN** 检查 `ConfirmButton.vue`
- **THEN** 它不 import `ElMessageBox`
- **AND** 它调用 `confirmDecision()` 并把 `severity` 原样透传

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

### Requirement: Every overlay closes through a single contract

所有弹层的关闭 MUST 经模板组件内部的单一 `requestClose(reason)` 入口，`reason` MUST 取 `confirm` / `cancel` / `dismiss` / `esc` / `mask` / `programmatic` / `route` / `unmount` 之一；模块 SHALL NOT 直接改写可见性绕过 `beforeClose` 守卫。含未保存内容的弹层 MUST 提供 `beforeClose`，守卫返回 `false` 时 MUST 保持打开且不 emit 关闭事件。关闭完成后 MUST 释放焦点、滚动锁与弹层 DOM（`destroy-on-close` 或 `v-if`），MUST NOT 残留遮罩或滚动锁定。

#### Scenario: Closing by the explicit button

- **WHEN** 用户点「取消」或「关闭」
- **THEN** 模板以 `cancel`（或表单的 `cancel`）为 reason 关闭
- **AND** 弹层 DOM 卸载、遮罩移除、页面可滚动

#### Scenario: Closing by ESC

- **WHEN** 用户在弹层上按 ESC
- **THEN** 模板以 `esc` 为 reason 关闭
- **AND** 编辑态弹层先跑 `beforeClose`，被拒绝时保持打开

#### Scenario: Mask click is blocked by policy

- **WHEN** 用户在表单、确认、编辑态抽屉上点击遮罩
- **THEN** 不产生任何关闭事件，也不出现 `mask` reason
- **AND** 只读提示与只读抽屉点遮罩则以 `mask` 关闭

#### Scenario: Guard rejects the close

- **WHEN** 用例行抽屉有未应用改动、用户点关闭
- **THEN** `beforeClose` 返回 `false`，抽屉保持打开、改动仍在
- **AND** 不 emit 关闭事件、不注销注册表

#### Scenario: Route change releases every overlay

- **WHEN** 带打开的弹层切换路由
- **THEN** 所有阻塞层以 `route` 为 reason 关闭
- **AND** 新页面没有残留遮罩与滚动锁

### Requirement: Overlay lifecycle is observable in development and guarded in CI

开发模式 MUST 提供弹层注册表，记录每次打开的模板、来源模块与关闭原因；MUST 在以下情况向控制台告警：同时打开的阻塞层超过 1、关闭后 400ms 内仍未注销、路由变化后仍有阻塞层、关闭原因缺失。CI MUST 以基线方式监测弹层规模（dialog 数、自写 `#footer` 数、宽度种类、原生 `title` 数），任一指标增长即失败。

#### Scenario: Nested modals are reported

- **WHEN** 在一个弹层未关时又打开第二个阻塞层
- **THEN** 开发控制台输出 `[overlay-guard]` 告警，指出两个模板与来源模块
- **AND** 生产构建不输出该告警

#### Scenario: Leaked overlay is reported

- **WHEN** 弹层关闭后 400ms 注册表仍持有该条记录
- **THEN** 开发控制台报「未注销」，并给出模板与来源
- **AND** 该条记录不计入「当前打开数」

#### Scenario: CI baseline blocks growth

- **WHEN** 某次提交新增了一个弹层或一处自写 `#footer`
- **THEN** `npm run audit:overlays -- --check` 以非 0 退出并指出新增项
- **AND** 基线只能通过显式更新基线文件来调整
