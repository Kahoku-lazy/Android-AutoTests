## Context

当前前端有 107 个 `.vue`、49 个 CSS 文件、1034 个类名，控件皮肤分散在 8 个共享样式、28 个模块 CSS 与 72 个内联 `<style>` 中。`add-frontend-controls-pool` 已建立 `ControlPager/Chip/Search/Select/Seg` 与 `/dev/controls`，但没有收口按键、表格、页签与状态标签，也没有死代码门禁。动机见 proposal.md - Why。

## Goals / Non-Goals

**Goals:**

- 清掉已确认的死代码，并加门禁防回流。
- 让同类控件只有一套共享皮肤来源，模块只表达差异。
- 让 `/dev/controls` 成为完整组件目录，承载回归对照。
- 让令牌与类名的引用可验证。

**Non-Goals:**

- 不改后端接口、数据模型、鉴权与任务调度。
- 不重做页面布局与交互流程，不引入新的视觉风格。
- 不迁移 `chat-composer__chip`（附件标签，带删除交互）、`doc-tag`（section 装饰）、`session-status`（状态点 glyph + tooltip，不是文本标签）等按设计保留的例外。
- 不追求 100% 令牌化；只处理本次清单内的类名与令牌。

## Decisions

### 1. 收口边界：按“语义控件”而不是“外观相似”合并

只迁移表达状态/选择的语义控件；行内标识（`case-chip`、`creator-tag`、`lk-badge`、`rv-badge`）保留各自类，但统一使用共享 token 组合：

- `ControlChip` 增加 `tone` 映射使用方（页面侧函数），组件本身不接业务枚举。
- `status-pill`、`report-status`、`ops-state`、`eval-chip`、`session-status` 迁 `ControlChip`；`chat-composer__chip`、`doc-tag` 保留。

备选：把所有 chip 类都换 `ControlChip`。否决原因：附件标签有删除按钮，装饰标签不是状态语义，强行合并会破坏 a11y 与交互。

### 2. 表格皮肤：`AppTable` 的 `skin` 变体 + 单一 `table.css`

`AppTable` 已有 `skin` prop（`paper` / `flat`），但基底几何仍散落在 `style.css`、`workbench-theme.css` 与模块 CSS。方案：

- 新建 `shared/styles/table.css`，定义 `.ac-table-wrap` 与两种 skin 的完整几何（表头、行高、单元格内边距、边框）。
- `AppTable` 只负责 class 组合：`ac-table-wrap ac-table-wrap--{skin}`。
- 模块 CSS 只允许设置强调色与列宽，不得重定义 padding / height / font-size。

备选：每个模块保留自己的 table CSS。否决原因：`bug-table` 与 `report-table` 已逐字相同，继续保留会产生第三、第四份拷贝。

### 3. 按键：三套体系收敛为两套 + Element Plus 例外

- 列表/工具条：`control-key`。
- 表单/弹窗/空态：`DoodleBtn`。
- `el-button` 只保留在 Element Plus 内部必须的场景（如表格选择列、分页器内部），不再叠 `wb-btn` 皮肤。
- 删除 `wb-btn`（全仓无引用）。

### 4. 未引用代码门禁：确定性检查硬门禁，类名检查先报告后收紧

- 硬门禁：孤立 CSS 文件、0 引用共享组件、`var()` 未引用且不在确认清单的 token 之外的确定性项。
- CSS 类名引用检查受动态类名影响，先产出报告并设基线，第二批再升级为硬门禁。
- 例外清单放在 `frontend/tests/style-exceptions.json`，登记必须保留的动态类（`:deep`、Element Plus 运行时、过渡类、highlight.js）。

### 5. 看板：分区 + 变体矩阵

`DevControls.vue` 扩成 8 个分区（按键/表格/标签/输入/分页/分段/页签/卡片），每区渲染全部变体；样式全部使用公共类，不写看板私有皮。生产构建仍用 `import.meta.env.DEV` 排除路由。

### 6. 令牌清理：先出清单再删

`tokens.css` 83 个、`tokens/report-generator.css` 33 个未引用变量，其中可能包含动态消费。先产出 `temps/token-unused.md` 人工确认，再分批删除；不在本轮一次性批量删，避免破坏动态主题。

## 模块防火墙自检

- 跨 App import：本变更只改 `frontend/`，不涉及后端 App 之间的 import。
- 禁止跨 App import service/runner/consumer/state_machine：不涉及。
- 所有 INSERT/UPDATE/DELETE 收敛到 `api.py`：不涉及，前端无写库。
- 前端不直连数据库、仪表盘不做写操作：保持。
- 新跨模块依赖：仅前端 `shared/` 被模块引用，方向为 `modules → shared`，符合现有边界。

## Risks / Trade-offs

- [视觉回归] 标签与表格收口会改变部分页面外观 → 每个批次逐页 1440/1280 截图对照，先小范围再扩面。
- [动态类名误判] 死类检查可能把 `v-for` 拼接类判死 → 例外清单 + 先报告后门禁；已覆盖字符串拼接与模板字面量。
- [与并发改动冲突] 工作区存在令牌重构未提交改动 → 按文件分批提交，先做只删不改的批次。
- [删除组件影响未发现引用] `TaskCountBars` / `AppTabs` / `SplitHandle` 可能有动态引用 → 删除前全仓搜 kebab 与 Pascal 两种形式，并在构建后检查。
- [令牌批量删除破坏主题] → 只删除人工确认清单内的项，保留别名与动态消费。

## Migration Plan

1. 批次 1（只删）：死组件、孤立 CSS、散落死类、`wb-btn`。
2. 批次 2（标签）：`ops-state` → `status-pill` → `report-status` → `eval-chip` → `session-status`，每迁一处删对应 CSS 并截图。
3. 批次 3（表格）：`table.css` + `AppTable` skin，迁 bug/report/device/bank。
4. 批次 4（按键与看板）：边界文档、看板扩容。
5. 批次 5（令牌）：清单确认后分批删。
6. 回滚：每批次独立提交，可按批次 revert；`table.css` 与控件 CSS 变更保留旧类名一版（标记 `@deprecated`）以便回退。

## Open Questions

- 令牌 138 项中哪些属于动态消费，需要实现阶段逐项确认；不影响 specs 与任务拆分。
