## Context

浮层分两根轴：阻塞层（`overlay-taxonomy`：modal / drawer）与非阻塞层（本单：tooltip / popover / dropdown / select 下拉 / toast）。非阻塞层在实现上其实是同一族——Element Plus 的 tooltip、popover、dropdown、select 下拉、date-picker 面板都挂在 `.el-popper` 上，一个基类、五种交互契约。

现状（`frontend/src` 逐处清点）：

- **tooltip 两套**：2 处 `el-tooltip`（`device-pool/components/DeviceStatusCell.vue`），**53 处原生 `title`** 散在 22 个文件；其中 1 处是 `ai-assistant/evals.vue` 里 `iframe` 的可访问性 `title`，不属于视觉提示。
- **popover 只有一例，皮肤却写在模块里**：`case-manager/components/SheetColumnMenu.vue` 的 `:global(.el-popover.case-col-pop)` 直接给了边框 / 圆角 / 阴影，全局没有任何 popper 皮肤。
- **dropdown 与 select 下拉回落到 Element Plus 出厂外观**：1 处 `el-dropdown`（`device-pool/components/DeviceActionsCell.vue`「更多操作」）、22 个 `el-select`（13 个文件）、1 个 `el-date-picker`。
- **零 popper 令牌**：`tokens.css` 与 `style.css` 里都检索不到 `popper`。

约束：令牌真值只在 `shared/styles/` 令牌层；通用组件配色用 `--comp-<组件>-<场景>`；不新增色值（全部复用已登记原子）；`ElMessage` 已有纸面皮肤，本单不改它；阻塞层归 `overlay-taxonomy`，本单不碰 `el-dialog` / `el-drawer` / `ElMessageBox`。

### 存量清点：53 处原生 `title`

| 文件 | 处数 | 典型用途 | 目标 |
|---|---|---|---|
| `shared/components/AppSidebar.vue` | 7 | 折叠时的导航名、展开/收起 | `aria-label` + `AppTooltip` |
| `ai-assistant/components/AssistantCard.vue` | 5 | 卡片标题与两行说明截断 | `AppTooltip` |
| `ai-assistant/components/SessionWorkbench.vue` | 4 | 会话标题截断 | `AppTooltip` |
| `ai-assistant/components/ChatComposer.vue` | 3 | 输入区图标按钮 | `aria-label` + `AppTooltip` |
| `ai-assistant/components/AssistantLanePanel.vue` | 2 | 线路名截断 | `AppTooltip` |
| `ai-assistant/evals.vue` | 2 | 评分点提示 / `iframe` 标题 | 1 处迁 `AppTooltip`，`iframe` 保留 |
| `ops-console/model-configs.vue` | 4 | 模型名、地址截断 | `AppTooltip` |
| `ops-console/index.vue` | 2 | 账号名、原因截断 | `AppTooltip` |
| `ops-console/components/OpsModelAddressCell.vue` | 1 | 地址截断 | `AppTooltip` |
| `device-pool/index.vue` | 2 | 锁定者、状态说明 | `AppTooltip` |
| `device-pool/components/DeviceIdentityCell.vue` | 2 | 序列号、地址截断 | `AppTooltip` |
| `device-pool/components/DeviceActionsCell.vue` | 1 | 「更多操作」图标按钮 | `aria-label` 保留，`title` 改 `AppTooltip` |
| `case-manager/components/SheetTable.vue` | 3 | 用例号 / 标题 / 时间截断 | `AppTooltip` |
| `case-manager/components/CaseChip.vue` | 1 | 标签全文 | `AppTooltip` |
| `task-list/components/TaskBoard.vue` | 2 | 用例标签、创建人 | `AppTooltip` |
| `task-list/components/CasePicker.vue` | 1 | 用例标题截断 | `AppTooltip` |
| `bug-manager/components/BugIdentityCell.vue` | 1 | BUG 编号 | `AppTooltip` |
| `knowledge-search/components/HitCard.vue` | 1 | 来源截断 | `AppTooltip` |
| `knowledge-search/components/ModulePanel.vue` | 1 | 目录路径截断 | `AppTooltip` |
| `report-generator/viewer/index.vue` | 1 | 甘特条标题 | `AppTooltip` |
| `shared/components/SketchCard.vue` | 1 | 删除按钮 | `aria-label` + `AppTooltip` |

合计 53 处，全部迁移；`iframe` 的 a11y `title` 不计入。

## Goals / Non-Goals

**Goals:**

- 非阻塞浮层只有一套外观来源（`style.css` 的 `.el-popper` + `--comp-popper-*`）。
- tooltip 只有一种实现（`AppTooltip`），53 处原生 `title` 收口（`iframe` 例外）。
- popover 皮肤从模块收回全局。
- dropdown 与 select 下拉的菜单项跟平台状态色。
- 用门禁把三件事钉住：无原生 `title`、无模块 popper 皮肤、无裸 `el-tooltip`。

**Non-Goals:**

- 不改阻塞层（那一半在 `overlay-taxonomy`）。
- 不改 toast（`ElMessage` 已是纸面）。
- 不改任何浮层的触发方式、数据与业务流程。
- 不引入自建定位 / 碰撞逻辑（全部交给 Element Plus）。
- 不给 popper 加手绘箭头或贴纸装饰。

## Decisions

### D1 层级按「阻不阻塞」定，不按模块定

```text
阻塞层（有遮罩、锁焦点）：modal → ElMessageBox / el-dialog
                          drawer → el-drawer
非阻塞层（无遮罩、不锁焦点）：tooltip / popover / dropdown / select 下拉 / toast
```

层级是交互契约，不是视觉风格。任何「要不要挡页面」的判断只看这一条；模块名、业务名不参与。

### D2 一套 popper 皮肤挂在 `.el-popper` 基类上

| 令牌 | 值 |
|---|---|
| `--comp-popper-bg` | `var(--app-bg-card)` |
| `--comp-popper-border` | `1px solid var(--color-ink-79)` |
| `--comp-popper-radius` | `var(--app-radius-sm)` |
| `--comp-popper-shadow` | `4px 4px 0 0 var(--color-indigo-13)` |
| `--comp-popper-pad` | `var(--app-space-xs) var(--app-space-sm)` |

`is-light` 与 `is-dark` 两种 popper 都改成纸面（EP 的 tooltip 默认是 `is-dark` 深色气泡），箭头隐藏，改用 6px 偏移 + 硬影方向表达锚点。

备选 (a)：只给 tooltip 做皮肤、select 不动。否决：select 下拉仍是白框，浮层依旧两套语言，D2 的目的落空。备选 (b)：四类各写一套类。否决：四份皮肤就是四个漂移点，正是现在 popover 皮肤跑进模块的成因。

### D3 tooltip 用 `AppTooltip` 包 `el-tooltip`，不自建

```ts
// shared/components/AppTooltip.vue
props: {
  content: string
  placement?: "top" | "bottom" | "left" | "right"   // 默认 top
  disabled?: boolean
  offset?: number                                     // 默认 6
}
slots: default   // 唯一引用元素
```

内部只用 `el-tooltip`，皮肤由全局 `.el-popper` 提供，组件本身不写颜色。

备选 (a)：保留原生 `title`，只统一视觉。否决：原生 `title` 的延迟、字体、位置都不可控，没法被样式化，等于没收敛。备选 (b)：自建 CSS tooltip。否决：要自己处理碰撞检测、视口翻转、键盘可达，成本远高于收益。

### D4 popover 皮肤回全局，`popper-class` 只留布局

`SheetColumnMenu.vue` 删除 `:global(.el-popover.case-col-pop)`；`popper-class` 仅当需要宽度 / 最大高度时保留，且不得含颜色、边框、圆角。

### D5 菜单项状态色取令牌

| 状态 | 取值 |
|---|---|
| 悬停底 | `var(--app-highlight)` |
| 悬停文字 | `var(--app-text-primary)` |
| 选中字重 | `var(--app-font-weight-heavy)` |
| 禁用文字 | `var(--app-text-disabled)` |

覆盖 `.el-dropdown-menu__item` 与 `.el-select-dropdown__item`，两者同口径。

### D6 门禁独立成 `lint:float`

`frontend/tests/check-float-usage.mjs`：

1. 扫描模板，`title` / `:title` 命中在非白名单标签上即失败（白名单：`iframe`、`el-*` 组件 props、原生表单控件）。
2. `:global(.el-popper` 全仓命中必须为 0。
3. `<el-tooltip` 只允许出现在 `AppTooltip.vue`。

备选：并进 `overlay-taxonomy` 已规划的 `lint:overlay`。否决：两单独立落地，合并会让谁先谁后变成硬依赖；两条门禁各查各的域，互不等待。

## 模块防火墙自检

- 跨 App import：无后端改动。
- INSERT / UPDATE / DELETE 收敛到 `api.py`：不涉及。
- 前端不直连数据库：不涉及。
- 前端依赖方向：新增 `modules/**` / `shared/**` → `shared/components/AppTooltip.vue` 的单向引用；`AppTooltip` 不 import 任何模块。
- 新增第三方依赖：无（复用 Element Plus 的 `el-tooltip`）。

## Risks / Trade-offs

- [22 个 select 与 1 个 date-picker 的下拉全站换皮，视觉回归面最大] → 逐页回归清单：`ai-assistant`（4）、`case-manager`（2）、`device-pool`（2）、`knowledge-search`（2）、`ops-console`（2）、`task-list`（2）、`serial-log`（1）；每页至少打开一个下拉与一个日期面板。
- [53 处 `title` 迁移里，图标按钮去掉 `title` 会丢可访问名] → 迁移规则：图标按钮一律 `aria-label` + `AppTooltip`；单测断言按钮仍有可访问名。
- [`el-tooltip` 在 `disabled` 元素上不触发] → 用包裹元素承载触发，不给禁用按钮本身挂 tooltip。
- [`teleported="false"` 的 popover 在表格滚动容器内会被裁剪] → 保持 `SheetColumnMenu` 现有 teleport 设置不变，只换皮肤，不动定位。
- [`.el-popper` 基类还会命中未来新增的 popper 组件（如 cascader）] → 这是设计意图（一套皮肤），但每次新增组件需随单验收一次。
- [箭头隐藏后 tooltip 指向变弱] → 用 6px 偏移 + 4px 硬影方向表达锚点；若验收认为不够，再加纸面小三角（同一令牌，不新增色值）。

## Migration Plan

五段，每段可独立回滚：

1. **令牌与 popper 皮肤**：`--comp-popper-*` + `.el-popper` 基类 + 箭头；`ElMessage` 不受影响。验收：`npm run lint:styles` + 四类浮层截图。
2. **菜单项状态色**：`.el-dropdown-menu__item` / `.el-select-dropdown__item`。
3. **`AppTooltip` 与单测**：新组件 + 渲染用例；此时无调用方。
4. **53 处迁移**：按模块分五批（`shared` 8、`ai-assistant` 14、`ops-console` 7、`device-pool` 7、其余 17），每批同一 PR 改对应 P0 用例。
5. **门禁与文档**：`check-float-usage.mjs` + 三处接线 + `frontend-style.md` 补层级表。

回退：1–3 增量；4 按模块回退；5 移除 `cmd_gate` 与 CI 里的 `float-usage` 即解除。
