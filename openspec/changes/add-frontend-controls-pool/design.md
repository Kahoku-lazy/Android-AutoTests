## 架构：两层池子

```text
页面 / 模块
   │  只用（尽量不写几何）
   ├── 组件池  shared/components/controls/*.vue      ← 行为、结构、a11y
   │      └── 内部只用类
   ├── 类池    shared/styles/controls.css             ← control-key / search / select / chip / pager
   │      └── 只用令牌
   └── 令牌层  tokens.css + tokens/{module}.css       ← --comp-control-* / --comp-chip-*
```

判定规则（写入门禁说明，不靠人记）：

1. **无状态 + 纯视觉** → 只给类，页面写原生元素（按钮、输入框外框、chip 外观）。
2. **有内部状态**（分页、分段、搜索防抖）→ 组件。
3. **结构会重复 ≥3 处**（分页、chip 语义映射）→ 组件。
4. **必须统一的 a11y 契约**（分页可读名、chip 状态读法）→ 组件。

## 组件 API

### ControlPager

```ts
props: {
  page: number
  totalPages: number
  count?: number            // 总条数；无则不显示「共 N 条」
  disabled?: boolean
}
emits: { change: [page: number] }
slots: { lead?: void }      // 左侧内容，如「显示行数」分段
```

渲染：`第 X / Y 页 · 共 N 条` + 两枚 `control-key control-key--lg` 图标键，`aria-label/title` 为「上一页」「下一页」，单页时两键禁用且可见。

### ControlChip

```ts
props: {
  label: string
  tone?: "neutral" | "success" | "warning" | "danger" | "info"
  dot?: boolean
}
slots: { default?: void }   // 覆盖 label，用于图标 + 文本
```

皮肤：`control-chip`（2px 描边 / 2px 直角 / 16px / 常规字重）。语义色只来自 tone 五档；业务类型色通过模块内的 tone 映射函数（如 `modelKindTone`）落到五档，组件不接收颜色 props。

### ControlSearch

```ts
props: {
  modelValue: string
  placeholder?: string
  clearable?: boolean        // 默认 true
  width?: "sm" | "md" | "full"   // 248 / 280 / 100%
}
emits: { "update:modelValue": [string]; enter: [string] }
slots: { prefix?: void }
```

内部 `el-input` + `.control-search` 外框；不接管业务过滤逻辑。

### ControlSelect

```ts
props: {
  modelValue: string | number | null
  options: { label: string; value: string | number }[]
  placeholder?: string
  clearable?: boolean
  width?: "sm" | "md" | "full"
}
emits: { "update:modelValue": [value] }
```

内部 `el-select` + `.control-select`；表单/弹窗内仍用 `sketch-kit`，不使用本组件。

### ControlSeg

```ts
props: {
  modelValue: string | number
  items: { label: string; value: string | number }[]
}
emits: { "update:modelValue": [value] }
```

用于「显示行数」「状态切换」这类互斥小分段，替代 `page-size-btn` / `task-create__seg-btn`。

## 文件布局

```text
frontend/src/shared/components/controls/
  ControlPager.vue
  ControlChip.vue
  ControlSearch.vue
  ControlSelect.vue
  ControlSeg.vue
frontend/src/views/dev-controls.vue        ← 看板，仅 dev 注册
frontend/tests/shared/controls/
  pager.spec.ts  chip.spec.ts  search.spec.ts  select.spec.ts  seg.spec.ts
```

## 治理扩展

`frontend/tests/controls.manifest.json` 增加：

```json
{
  "components": {
    "ControlPager": {
      "file": "shared/components/controls/ControlPager.vue",
      "classes": ["control-key", "control-key--lg", "control-key__icon"],
      "props": ["page", "totalPages", "count"],
      "status": "stable"
    }
  }
}
```

门禁批 7 新增三条：

1. 页面使用未登记组件 → 失败。
2. 组件内部出现 `border-radius` / `padding` 等几何字面量（非 `var()`）→ 失败（沿用批 5 规则）。
3. 使用组件的页面再声明同类私有类（如 `.foo-pager`）→ 失败（只降不增基线）。

## 迁移矩阵

| 批次 | 范围 | 文件 | 站点 | 预计 |
| --- | --- | --- | --- | --- |
| 1 | `ControlPager` + `ControlSeg` | ops×2、bug、report、device、task、dashboard、serial | 8 页分页 + 3 处分段 | 1.5 天 |
| 2 | `ControlChip` | bug（status/badge/detail）、device（vis）、ops（kind/identity）、evals（eval-chip） | 约 18 处 | 1 天 |
| 3 | `ControlSearch` + `ControlSelect` | 5 页搜索替换、serial 日志搜索、CasePicker、7 处列表下拉 | 14 处 | 1 天 |
| 4 | 看板 + 门禁 + 文档 + 截图 | dev-controls、manifest、spec、8 页截图 | — | 1 天 |

**明确排除**：`ai-assistant`（`SessionWorkbench.vue` 15 处 session-status、`AssistantCard`/`sop` chip），等并发重构落地后另立变更；`doc-tag` 作为 section 标题装饰保留；`chat-composer__chip` 属于附件标签（带删除交互），不并入 `ControlChip`。

## 验收标准

- 8 个页面在 1440 / 1280 下：分页键 34×34、图标键有可读名、页码文案唯一；标签 2px / 2px / 16 统一；搜索与下拉几何一致。
- 看板 `/dev/controls` 能渲染全部变体，生产构建不出现该路由。
- `vitest` 全绿 + 5 个组件单测；`lint:styles` 七批、`typecheck`、`lint:lines` 通过。
- manifest 中 5 个组件状态为 `stable`，迁移页面全部登记。

## 风险与对策

| 风险 | 对策 |
| --- | --- |
| 组件 props 膨胀（尤其 Pager） | 只保留四个 props；扩展走插槽 |
| chip 类型色被拆散 | 统一 `--comp-chip-accent`，由模块类注入 |
| 迁移引入视觉回归 | 每批只动一类，逐页截图对照；不合并批次验收 |
| 与并发重构冲突 | 第一批避开 ai-assistant；每批独立提交 |
| 池子变“死角” | 看板 + manifest 状态位，季度清理 `deprecated` |

## 工作量

| 项 | 人天 |
| --- | --- |
| 5 个组件 + 单测 | 2 |
| 4 批迁移 | 3.5 |
| 看板 + 门禁 + 文档 | 1 |
| 验收截图与回归 | 0.5 |
| 合计 | **7（含 1 天缓冲）** |
