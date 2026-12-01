## Why

「按序号取一笔卡面颜色和倾斜角」是这个仓库的既有约定：`shared/helpers/sketchCard.ts` 提供 `sketchToneAt(i)` / `sketchTiltAt(i)`，要求调用方成对写 `:tone="sketchToneAt(i)" :tilt="sketchTiltAt(i)"`。这条两属性组合现在有 5 处（仪表盘 4 处、用例项目列表 1 处），跨 `AppCard` 与 `SketchCard` 两种卡。每加一张卡就要抄一遍这两个属性，且两个组件各自维护 `tilt` 的默认值（0.3 / -1.2），调用点看不出「不传就等于第几号」。

## What Changes

- `AppCard` 与 `SketchCard` 各新增 `seed?: number`：传入时用 `sketchToneAt(seed)` / `sketchTiltAt(seed)` 推导卡面色与倾斜角；显式 `tone` / `tilt` 仍然优先，不传 `seed` 时行为与现在完全一致（`AppCard` 0.3°、`SketchCard` -1.2°）。
- 5 处调用点由两属性改成 `:seed="i"`，对应的 `sketchToneAt/sketchTiltAt` 导入随之删除。
- MUST 保持渲染结果不变：同一 `seed` 推导出的色值与角度与原来手写的一致。

## 关联文档

`ARCH-仪表盘数据与文件链路-2026-11-30.html`（通用共享层的 `AppCard.vue`）。不新增接口、不改路由、不改数据。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无）

纯重构：卡片对外 props 只增不改，渲染结果不变，因此 `skip_specs: true`。

## Impact

- 前端：`shared/components/AppCard.vue`、`shared/components/SketchCard.vue`、`modules/dashboard/index.vue`、`modules/case-manager/ProjectList.vue`
- 依赖方向：两个卡组件引用 `shared/helpers/sketchCard`（同层，无新增跨层依赖）
- 测试：`frontend/tests/**` 中若有卡组件用例，需确认默认值与 `seed` 推导都对
