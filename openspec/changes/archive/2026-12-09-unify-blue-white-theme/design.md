## Context

现状：`tokens.css` 的 `--app-bg-card: #f7f3e8`、`--app-bg-subtle: #f3efe2`、`--app-highlight: #fcdc6b` 与 `--el-color-primary: #f7c948` 仍是纸黄；`--font-size-sm` 解析为 20px，83 条声明在消费；`style.css` 的 `.el-dialog__body` / `.el-drawer__body` / `.el-form-item__label` 硬编码 14。2026-12-09 已合入 `unify-card-surfaces`、`unify-button-tones`、`unify-tabs`、`unify-tags-tables`（部分任务仍在收尾），按键、页签、标签、表格、卡片表面已有收敛产物；本变更只做主题、字号与覆盖门禁，不重做这些收敛。

## Goals / Non-Goals

**Goals:**

- 用一组 L0 令牌 + 全局皮肤，把画布、卡片、表格、输入、弹层、页签统一到蓝白/浅薄荷。
- 把字号刻度收为 14/16/18/20/24/32，正文 16/400，表头 18 无字距，弹窗/抽屉正文 16。
- 用 surface manifest 覆盖 15 条生产路由 + 22 个子页，自动断言纸底、字号、表头字距与控制件。
- 登录页零 diff，保留为唯一例外。

**Non-Goals:**

- 不改路由、布局、交互、接口与业务数据。
- 不重做已收敛的按键 tone、页签、标签、表格 skin、卡片 surface 结构。
- 不引入暗色模式，不改图表系列色与画布绘制色。
- 不为单个页面开“只改这页”的私有令牌。

## Decisions

### 1. 画布只挂在 `.app-shell`，不覆盖 `--paper`

新增 `--app-bg-page: color-mix(in srgb, var(--color-blue-89-s93-fill-ui) 11%, var(--color-green-87-s69-fill-ui) 11%, var(--color-white-100-s00-fill-ui))`，只赋给 `.app-shell`。备选是直接改 `--paper`，但会连带侧栏、页头与登录页横线本；否决。

### 2. 表面色复用既有蓝白族，不新增色相

`--app-bg-card` → `--comp-dialog-surface`（白）；`--app-bg-subtle` → 蓝 16% + 绿 16% + 白 68%（`#eefaf7`）；`--app-bg-input` → 白；`--app-highlight` → blue-89；`--comp-sheet-bg` → 白。Element 的 `--el-color-primary` 映射 blue-53，`--el-fill-color-blank` 白，`--el-fill-color-light` 画布色。这样复用已归档 `overlay-blue-theme` 的色族，不新增视觉语言。

### 3. 表格表头保持 18/600，只去字距与大写

flat 皮肤的表头实际是白底（运行时实测），纸黄来自单元格与容器而非表头。方案不改表头底色，只把 `letter-spacing` 归零、去掉 uppercase；否则会与 BUG 单基准不一致。备选是把表头降到 16，会让表头小于正文，否决。

### 4. 字号用“一个令牌 + 角色修正”

把 `--font-size-sm` 20→16，覆盖 83 条声明；保留 20 的 `--app-size-lg`（卡片标题 / KPI 标签 / SOP 名 / SectionBar）。再显式修正：SketchCard 标题 20、AssistantCard 名称 20、设备名 16、评测行 16、meta 14、表头 18、body 16/400/1.55。备选是逐页改 83 处，维护成本高且继续漂移，否决。

### 5. 子页壳在 L1 一次修，不靠页面继承

`style.css` 的 dialog/drawer body 14→16、form label 14→16、input 14/20→16、footer 键 14→16；去掉输入/表格的 `!important`，让弹层皮肤生效。所有 `FormDialog` / `DetailDrawer` 自动继承，模块只保留差异。

### 6. Surface manifest 作为硬门禁

新增 `frontend/tests/surfaces.manifest.json`：路由 + 打开动作 + 期望状态 + 豁免标记。脚本逐条打开，断言背景 HSL（15–75、S≥8%、L≥55、面积≥500）无纸底、字号集合、表头字距、输入/弹层三态；`/login` 只截图不断言纸底。备选是人工截图巡检，无法防回归，否决。

### 7. 与 unify-* 的边界

`unify-button-tones` / `unify-tags-tables` 尚在收尾：本变更不修改其组件 API 与类名，只改它们消费的令牌与表面几何；若其未合并完成，本变更的 C1/C2 需在其合并后再落，避免同文件冲突。

## 模块防火墙自检

- 跨 App import：本变更只改 `frontend/`，不涉及后端 App 之间的 import。
- 服务/runner/consumer/state_machine：不涉及。
- INSERT/UPDATE/DELETE：不涉及，前端无写库。
- 前端不直连数据库、仪表盘不做写操作：保持。
- 新跨模块依赖：仅 `modules → shared`，与现状一致。

## Risks / Trade-offs

- [白面后层次变平] → 1px blue-82 描边 + 柔和影 + 浅薄荷底分层，不靠重色块。
- [全局令牌影响 49 个文件] → C1 只换值不改结构；回退 = 还原 tokens 的 16 条与 Element 映射。
- [字号收缩引起换行/高度变化] → 卡片用 min-height，不做固定高；1440/1280 逐页截图。
- [子页漏检] → manifest 先登记 15+22，再改；未登记即失败。
- [与 unify-* 并行冲突] → 先确认其合并；同文件按 C1/C2/C3 分批提交，逐批跑门禁。
- [登录被误改] → `--app-bg-page` 只挂 `.app-shell`，`--login-bg` 不动；manifest 对 `/login` 只截图。
