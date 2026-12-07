## Context

按 `frontend/src` 逐处清点，共 35 个弹层调用点（16 MessageBox / 14 dialog / 5 drawer）。分类上它们早就说得清，外观上却是 35 个各自为政的弹窗：

- **宽度不收口**：14 个 dialog 用了 8 种宽度（420 / 440 / 460 / 480 / 520 / 560 / 760 / 960），5 个 drawer 用了 3 种（520 / 760 / `min(460px, 92vw)`）。
- **底部不收口**：7 个 dialog 自己写 `#footer`，另外 7 个把按钮塞进正文（组件内部又各写一套）。
- **按钮不收口**：同一层弹窗里 `el-button`（删除设备、网络连接、登录错误）与 `DoodleBtn`（项目、助手、关键词…）混用。
- **关闭策略有漏洞**：模型配置抽屉是编辑表单，却没关「点遮罩关闭」，误点即丢改动。
- **确认框没有等级**：15 处 confirm 全写 `type: "warning"`，无一处 `confirmButtonClass`，删除类确认渲染柠黄主按钮。
- **确认框没有皮肤**：`el-message-box` 在全仓样式里零命中，回落到 Element Plus 出厂外观。

约束：令牌真值只在 `shared/styles/` 令牌层；`--comp-<组件>-<场景>` 是通用组件配色的合法命名；不新增色值（本单全部复用已登记原子）；`npm run lint:styles` 是硬门禁；`frontend-l5-overlay` 现有需求禁止自建 backdrop，覆盖层必须由 Element Plus 提供。

## 分类基线（存量清点 → 目标模板）

分类 = **容器**（内容形态）+ **语义**（是否决策、后果等级）；模板 = 该分类落到界面上的一张固定外壳。三个业务称谓（表单 / 详情 / 输入）在这里被拆回两轴，不再作为类目。

### MessageBox（16 处，全部是决策浮层 → 确认模板）

| # | 站点 | 业务动作 | 等级 | 确认文案 |
|---|---|---|---|---|
| 1 | `ai-assistant/components/AssistantEditor.vue` | 删除助手 | danger | 删除 |
| 2 | `ai-assistant/components/SessionWorkbench.vue` | 删除对话 | danger | 删除 |
| 3 | `ai-assistant/components/SopWorkflowEditor.vue` | 删除工作流 | danger | 删除 |
| 4 | `ai-assistant/chat.vue` | 删除对话 | danger | 删除 |
| 5 | `case-manager/components/SheetRowDrawer.vue` | 丢弃未应用草稿 | danger | 丢弃 |
| 6 | `case-manager/composables/useUnsavedGuard.ts` | 离开未保存页面 | danger | 离开 |
| 7 | `case-manager/ProjectList.vue` | 删除项目 | danger | 删除 |
| 8 | `case-manager/ProjectSheet.vue` | 删除用例 | danger | 删除 |
| 9 | `ops-console/index.vue` `confirm()` | 停用 / 启用、设为 / 取消运营、批量停用、重置密码 | warning | 确认 |
| 10 | `ops-console/index.vue` `batchPurge()` | 批量注销账号（输入短语） | danger | 注销 |
| 11 | `ops-console/model-configs.vue` | 删除模型 | danger | 删除 |
| 12 | `serial-log/composables/useCustomPorts.ts` | 删除自定义端口 | danger | 删除端口 |
| 13 | `serial-log/composables/useKeywordCrud.ts` | 删除关键词 | danger | 删除关键词 |
| 14 | `serial-log/composables/useLogPorts.ts` | 关闭监听 | warning | 关闭监听 |
| 15 | `shared/components/AppSidebar.vue` | 带未保存改动退出登录 | danger | 退出登录 |
| 16 | `shared/components/patterns/ConfirmButton.vue` | 由调用方传入（3 个使用点） | 透传，默认 danger | 透传 |

`ConfirmButton` 的三个使用点：`task-list/components/TaskBoard.vue`（清空任务）、`ai-assistant/eval-cases.vue` 两处（删除题目）、`knowledge-search/components/ModulePanel.vue`（删除模块，当前默认「确定」，需补 `confirm-text="删除"`）。

### Dialog（14 处 → 表单 / 提示 / 确认三种模板）

| # | 站点 | 内容形态 | 目标模板 | 现宽度 → 目标 |
|---|---|---|---|---|
| 1 | `ai-assistant/components/SopWorkflowSection.vue` | 新建/编辑工作流 | 窄表单 | 520 → 520 |
| 2 | `ai-assistant/eval-cases.vue` | 评测题编辑 | 宽表单 | 760 → 960 |
| 3 | `ai-assistant/index.vue` | 新建/编辑助手 | 窄表单 | 520 → 520 |
| 4 | `case-manager/ProjectList.vue` | 新建项目 | 窄表单 | 440 → 520 |
| 5 | `dashboard/components/ActivityTimeline.vue` | 活动历史 | 提示 | 560 → 440 |
| 6 | `device-pool/components/DisconnectDialog.vue` | 删除设备确认 | 确认 | 460 → 440 |
| 7 | `device-pool/components/NetworkConnectDialog.vue` | 局域网连接 | 窄表单 | 520 → 520 |
| 8 | `knowledge-search/components/EvalTriggerDialog.vue` | 触发评测 | 窄表单 | 520 → 520 |
| 9 | `knowledge-search/components/ModuleFormDialog.vue` | 知识库模块 | 窄表单 | 520 → 520 |
| 10 | `knowledge-search/components/RetrievalSettingsDialog.vue` | 检索设置 | 窄表单 | 520 → 520 |
| 11 | `serial-log/components/KeywordFormDialog.vue` | 关键词表单 | 窄表单 | 480 → 520 |
| 12 | `serial-log/components/PortFormDialog.vue` | 端口表单 | 窄表单 | 480 → 520 |
| 13 | `task-list/components/TaskBoard.vue` | 新建任务 | 宽表单 | 960 → 960 |
| 14 | `views/components/LoginErrorOverlay.vue` | 登录错误提示 | 提示 | 420 → 440 |

### Drawer（5 处 → 侧滑详情模板）

| # | 站点 | 形态 | 模式 | 现宽度 → 目标 |
|---|---|---|---|---|
| 1 | `bug-manager/components/BugDetailDrawer.vue` | BUG 单详情 | read | 520 → 520 |
| 2 | `case-manager/components/SheetRowDrawer.vue` | 用例逐行编辑 | edit | 520 → 520 |
| 3 | `ops-console/components/OpsUserDrawer.vue` | 账号详情 | read | `min(460px, 92vw)` → 520 |
| 4 | `ops-console/model-configs.vue` | 新建/编辑模型 | edit | `min(460px, 92vw)` → 520 |
| 5 | `serial-log/components/WifiPortPanel.vue` | 串口日志 | read | 760 → 760 |

结论：**19 个容器一个都不用换容器类型**，但 14 个 dialog 与 5 个 drawer 都要换外壳组件（11 个表单、2 个提示、1 个确认、5 个抽屉），其中 7 个 dialog 与 2 个 drawer 还要换宽度。分类解决「它是什么」，模板解决「它长什么样」。

## 模板定义

| # | 模板 | 容器 | 宽度 | 标题区 | 底部 | 关闭策略 | 破坏性操作 |
|---|---|---|---|---|---|---|---|
| 1 | 认证卡 | 整页卡片 | 既有 | 品牌标题 | 单提交按钮 | — | 无 |
| 2 | 窄表单弹窗 | `el-dialog` | 520 | 标题 + 关闭钮 | 取消 + 提交（可增补动作） | 遮罩不关、`destroy-on-close` | 无 |
| 3 | 宽表单弹窗 | `el-dialog` | 960 | 同上 | 同上 | 同上 | 无 |
| 4 | 提示弹窗 | `el-dialog` | 440 | 标题 + 关闭钮 | 关闭（可带次要动作） | 遮罩可关 | 无 |
| 5 | 确认弹窗 | `ElMessageBox` / `el-dialog` | 440 | 标题 + 图标 | 取消 + 动作词 | 遮罩不关 | severity 决定按钮 |
| 6 | 侧滑详情 | `el-drawer` | 520 / 760 | 标题 + 关闭钮 | 可选操作区 | read 可关 / edit 不关 | 可选 |

认证卡是页面级卡片（`LoginCard` + `RegisterCard` 已共用 `.auth-panel`），本轮只登记、不改代码。

四个模板组件统一放 `frontend/src/shared/components/patterns/`，与既有 `ConfirmButton` 同目录。

## Goals / Non-Goals

**Goals:**

- 用六个模板把 35 个弹层的**外观**收成六张脸，模块只填内容。
- 让模块在物理上无法自己开 `el-dialog` / `el-drawer`，从源头阻止第 15 个宽度出现。
- 让「后果等级」成为决策浮层的必填参数，并落到图标、确认按钮、确认文案、点遮罩策略四处。
- 让 `ElMessageBox` 与模板弹窗共用同一套纸面、同一套按钮几何。
- 把模板选型与宽度档位写成可引用的规则，补进 `.agents/lint/frontend-style.md`。

**Non-Goals:**

- 不改业务流程、后端接口与业务文案（除 `ModulePanel` 默认确认文案）。
- 不改认证卡外观，不把登录/注册改成弹窗。
- 不重做弹层内部字段布局、表格、抽屉内容区。
- 不引入富文本 / HTML 消息（`dangerouslyUseHTMLString` 保持 `false`）。
- 不替换 Element Plus（模板组件本身就是 `el-dialog` / `el-drawer` 的薄封装，不新增遮罩实现）。
- 不为暗色模式或主题切换做预留。

## Decisions

### D1 两轴分类 + 六模板：分类与外观各管一件事

容器轴（`MessageBox` / `Dialog` / `Drawer`）只按「内容绑不绑定一条记录」区分：`MessageBox` 是纯文本决策；`el-dialog` 是不绑定单条记录的一次性内容（表单、确认、历史、预览、提示）；`el-drawer` 是绑定单条记录的详情或编辑。语义轴先分 `content` / `decision`，只有 `decision` 再分三档等级。

模板是两轴落到界面上的固定外壳，不是第四个维度：同一容器下按内容形态再分（窄表单 / 宽表单 / 提示 / 确认），同一容器下按查看方式再分（侧滑详情）。

备选 (a)：沿用「危险确认 / 状态操作 / 输入确认 / 表单弹窗 / 详情抽屉」五类扁平枚举。否决：它把容器与语义压进同一维度——「表单弹窗」用容器命名、「危险确认」用语义命名——于是「模型配置用 drawer 做编辑」在分类里无处安放。备选 (b)：只按容器分三类、不做模板。否决：三类容器仍然允许 8 种宽度与 14 套底部，收敛不到「一种」。

### D2 后果等级只属于 decision 浮层

`content` 浮层不声明 severity：它们的主按钮是「提交 / 知道了」，不是「确认一个有副作用的决定」。给表单挂 severity 会推出「danger 表单」这种把提交按钮涂红的错误结论。表单内部的破坏性次级动作仍走 `ConfirmButton`，由它自带 severity。

### D3 决策层 API：severity 必填，选项集中

```ts
export type ConfirmSeverity = "danger" | "warning" | "info"

interface DecisionBase {
  title: string
  message: string
  cancelText?: string
}

export type DecisionOptions = DecisionBase &
  (
    | { severity: "danger"; confirmText: string }
    | { severity: "warning" | "info"; confirmText?: string }
  )

export type InputDecisionOptions = DecisionOptions & {
  placeholder?: string
  validate: (value: string) => true | string
  expected?: string
}

export function confirmDecision(opts: DecisionOptions): Promise<boolean>
export function confirmInput(opts: InputDecisionOptions): Promise<string | null>
```

`danger` 分支把 `confirmText` 设为必填，用类型系统落实「危险确认不得写『确定』」。`info` 当前无使用点，保留给无副作用的告知式确认，不为消灭空档硬造调用方。

| severity | `type` | `confirmButtonClass` | 点遮罩 | 确认文案 |
|---|---|---|---|---|
| danger | `error` | `el-button--danger` | 不关 | 必填（具体动词） |
| warning | `warning` | 不设置（主按钮） | 不关 | 可省略，默认「确认」 |
| info | `info` | 不设置（主按钮） | 不关 | 可省略，默认「确认」 |

统一选项：`dangerouslyUseHTMLString: false`、`distinguishCancelAndClose: false`、取消与关闭一律 resolve `false` / `null`，调用方不再写 `try/catch`。

### D4 用组件收口，不用 CSS 类收口

四个模板组件（`FormDialog` / `NoticeDialog` / `ConfirmDialog` / `DetailDrawer`）各自持有容器、宽度、头部、底部与关闭策略，模块只传 props 与 slot：

```ts
// FormDialog.vue —— 窄表单 / 宽表单共用，size 决定宽度
props: {
  modelValue: boolean
  title: string
  size?: "narrow" | "wide"      // md 520 / lg 960
  submitText: string
  submitting?: boolean
  submitDisabled?: boolean
}
emits: "update:modelValue" | "submit" | "cancel"
slots: default, hint, footer   // footer 缺省即「取消 + 提交」

// NoticeDialog.vue —— 提示：只读、遮罩可关，底部一个关闭类主按钮
props: { modelValue: boolean; title: string; dismissText?: string }
emits: "update:modelValue" | "close"
slots: default, footer   // footer 可增补「加载更多」这类次要动作

// ConfirmDialog.vue —— 带结构化正文的确认，与 MessageBox 同视觉
props: {
  modelValue: boolean
  title: string
  severity: ConfirmSeverity
  confirmText: string
  cancelText?: string
}
emits: "update:modelValue" | "confirm" | "cancel"
slots: default

// DetailDrawer.vue —— 侧滑详情，mode 决定关闭策略
props: {
  modelValue: boolean
  title: string
  size?: "md" | "lg"            // 520 / 760
  mode?: "read" | "edit"
  beforeClose?: (done: () => void) => void
}
emits: "update:modelValue" | "close"
slots: default, footer
```

底部按钮统一 `DoodleBtn`：取消 = `paper`、提交 = `yellow`、危险确认 = `danger`、提示 = `yellow`。`FormDialog` 的 footer 允许业务增补动作（表单里的「删除」、任务表单里的「开始运行」），但 MUST 沿用同一套按钮组件、尺寸与间距——收敛的是几何与位置，不是按钮个数。

备选 (a)：只定 CSS 类不建组件。否决：CSS 类拦不住第 15 个宽度，也拦不住模块自己写 `#footer`；组件 + 门禁才能把「一种」变成物理约束。备选 (b)：每个模板一个目录、各带样式文件。否决：四个组件的样式差异只在尺寸与按钮集，一套 scoped 样式加 size 变体足够，拆目录只会增加入口。

### D5 宽度从 8 种收敛到 3 种，抽屉从 3 种到 2 种

| 令牌 | 值 | 用于 |
|---|---|---|
| `--comp-dialog-width-sm` | `440px` | 提示、确认 |
| `--comp-dialog-width-md` | `520px` | 窄表单 |
| `--comp-dialog-width-lg` | `960px` | 宽表单 |
| `--comp-drawer-width-md` | `520px` | 侧滑详情（详情 / 工作台） |
| `--comp-drawer-width-lg` | `760px` | 串口日志 |

7 个 dialog 会改宽度：440→520、480→520 ×2、760→960、560→440、460→440、420→440；2 个 drawer 460→520。这是本单唯一有视觉回归风险的部分，逐项列进验收清单，不用「大致看一下」代替。

为什么必须改存量：收敛的实质就是消灭「同类不同宽」。若只约束新增，14 个存量弹窗仍会显示 8 种宽度，收敛不成立。

### D6 MessageBox 皮肤 + 按钮同几何

`.el-message-box` 在 `style.css` 里覆写骨架（背景 / 描边 / 圆角 / 阴影 / 宽度），令牌放 `tokens.css` 的 `:root`，与 `--comp-dialog-*` 同处；确认框内的 `.el-button` 与 `.el-button--danger` 覆写成模板按钮的几何（`--size-stroke-sketch` 描边、`2px` 圆角、硬偏移影、`heavy` 字重），让「确认弹窗」与「表单弹窗」的底部看起来是同一套按钮。

选 `--comp-messagebox-*` 而不是 `--el-messagebox-*`：`--el-*` 段是 Element Plus 变量映射（值必须 `var()` 原子），`--comp-<组件>-<场景>` 才是通用组件配色的登记命名。

### D7 危险实心按钮收敛到一个红色

实测对比度：`--color-red-69`(`#f56b6a`) + 白字 = 2.92:1（不足大字号 3:1）；`--color-red-46`(`#b23838`) + 白字 = 6.0:1，且 `--el-color-danger` 本来就映到后者。

| 令牌 | 值 |
|---|---|
| `--comp-btn-danger-bg` | `var(--color-red-46)` |
| `--comp-btn-danger-bg-hover` | `var(--color-red-29)` |
| `--comp-btn-danger-ink` | `var(--color-white)` |
| `--comp-btn-danger-border` | `var(--size-stroke-sketch) solid var(--ink)` |
| `--comp-btn-danger-shadow` | `2px 2px 0 var(--color-ink-05-a06)` |
| `--comp-btn-danger-focus` | `var(--color-red-69)` |

`.el-button--danger`（确认框）与 `.doodle-btn--danger`（触发按钮与模板按钮）都消费这一族。备选：红-69 + 墨字（5.8:1）——与 teal / yellow 同构后危险按钮不差明度，层级消失；只改确认按钮不改 `DoodleBtn`——同一动作两种红，把不一致搬到按钮上。

### D8 门禁扩成三条，一条对应一种复发

`frontend/tests/check-overlay-usage.mjs`：

1. `ElMessageBox` 只允许出现在 `shared/components/patterns/confirm.ts`。
2. `<el-dialog` / `<el-drawer` 只允许出现在四个模板组件里。
3. `src/style.css` 必须仍声明 `.el-message-box`（防止皮肤被删回默认）。

白名单写成显式数组，改白名单必须先改 spec。接入 `package.json` 的 `lint:overlay`、`utils/check_gates.py` 的 `overlay-usage`、`.github/workflows/ci-phase1.yml` 的 `gates`。

备选：ESLint `no-restricted-imports`。否决：只能拦 import，拦不住模板标签，也拦不住 `.vue` 写法差异。

### D9 `ConfirmButton` 的 `type` prop 删除而不是兼容

`type` 改为 `severity`，默认 `"danger"`（该组件只用于破坏性触发）。删除 `type` 后它会经 `$attrs` 落到 `el-button`，所以 `TaskBoard` 那处 `type="warning"` 必须显式改成 `severity="danger"`，迁移清单单列。

## 模块防火墙自检

- 跨 App import：本变更不含后端代码，不新增也不修改任何 `apps/**` 之间的 import。
- 禁止跨 App import service / runner / consumer / state_machine：不涉及。
- INSERT / UPDATE / DELETE 收敛到 `api.py`：不涉及。
- 前端不直连数据库；仪表盘不做写操作：不涉及。
- 前端依赖方向：新增 `modules/**` / `views/**` → `shared/components/patterns/{FormDialog,NoticeDialog,ConfirmDialog,DetailDrawer}.vue` 的单向引用，方向与既有 `modules → shared` 一致；`shared/` 不反向 import 任何模块，四个模板组件不 import 任何模块。
- 新增第三方依赖：无。

## Risks / Trade-offs

- [7 个 dialog 与 2 个 drawer 换宽度，视觉回归] → 宽度逐项列进验收清单（见分类基线表最右列）；`git diff` 里宽度行必须与表一一对应；不接受「同批还有其他值」。
- [4 个测试文件 stub 了 `el-dialog` / `el-drawer` 并断言 props] → `tests/login/p1/LoginErrorOverlay.spec.ts`、`tests/dashboard/p1/ActivityTimeline.spec.ts`、`tests/ops-console/p0/model-configs.spec.ts`、`tests/ai-assistant/p0/eval-cases-page.spec.ts`；模板组件内部仍渲染 EP 组件，stub 继续生效，只需改断言里的宽度值与 `.el-dialog__footer` 选择器。
- [7 个 spec 文件 mock 了 `ElMessageBox`] → 同一 PR 改 mock 目标为 `@/shared/components/patterns/confirm`；`sop-workflow-editor.spec.ts` 的 `toHaveBeenCalled` 断言要改到新模块上。
- [模型配置抽屉从 460 变 520 且换成 `DetailDrawer`] → 该文件同时改了宽度与外壳，单独一条验收任务；`mode="edit"` 后点遮罩不再关闭，属修复而非回归，验收清单标注。
- [活动历史从 560 变 440，列表行更窄] → 440 下每行约 18 个汉字，必要时允许行内换行；若评审认为过窄，回到 520 需同时改 `--comp-dialog-width-sm`，会影响提示与确认两处，故本单不做例外。
- [模板组件成为新的单点故障] → 四个组件各有渲染用例（可见性、底部按钮集、关闭策略、slot 透传），改坏会被 `vitest` 拦住。
- [`severity` 必填让补丁式改动也要表态] → 这是设计目标：每次决策都必须回答「删了能不能恢复」。
- [`ModulePanel` 确认文案从「确定」变「删除」] → 可见文案变更，列入验收清单。

## Migration Plan

七段推进，每段可独立回滚：

1. **令牌**：`tokens.css` 加模板宽度、`--comp-messagebox-*`、`--comp-btn-danger-*`。验收 `npm run lint:styles`。
2. **模板组件**：四个组件 + 渲染用例；此时无调用方。验收 `vitest tests/shared/p0`。
3. **表单弹窗**（11 处：窄 9 + 宽 2）换成 `FormDialog`，删掉模块自写 `#footer`。
4. **提示弹窗**（2 处）换 `NoticeDialog`；**确认**（16 处 MessageBox 迁 `confirm.ts`、删除设备换 `ConfirmDialog`）。
5. **抽屉**（5 处）换 `DetailDrawer`，`mode` 区分 read / edit。
6. **门禁**：脚本 + 三处接线。
7. **文档**：`.agents/lint/frontend-style.md` 补模板选型表与门禁行。

回退：1–2 是增量，删文件即回到现状；3–5 按模块回退（一处改动不跨模块）；6 移除 `cmd_gate` 与 CI 里的 `overlay-usage` 即解除门禁。
