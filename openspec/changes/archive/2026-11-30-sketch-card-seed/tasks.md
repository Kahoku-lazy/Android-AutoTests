## 1. 卡组件接 seed

- [x] 1.1 `shared/components/AppCard.vue`：新增 `seed?: number`；`tilt` 从 `withDefaults` 挪出，新增 `resolvedTilt`（显式 > `sketchTiltAt(seed)` > 0.3）；`resolvedTone` 增加「`seed` 优先于 `color` 映射」分支；验证：`npm run typecheck` 通过。
- [x] 1.2 `shared/components/SketchCard.vue`：新增 `seed?: number`；`tone`/`tilt` 从 `withDefaults` 挪出，改为 `resolvedTone` / `resolvedTilt`（显式 > `sketchToneAt/sketchTiltAt(seed)` > 原默认 `var(--c-dashboard)` / -1.2）；验证：同 1.1。

## 2. 迁移调用点

- [x] 2.1 `modules/dashboard/index.vue`：4 处 `:tone="sketchToneAt(n)" :tilt="sketchTiltAt(n)"` 改为 `:seed="n"`，删除 `sketchToneAt/sketchTiltAt` 导入；验证：`grep -c "sketchToneAt" index.vue` 为 0。
- [x] 2.2 `modules/case-manager/ProjectList.vue`：`SketchCard` 的 `:tone`/`:tilt` 改为 `:seed="index"`，删除导入；验证：同 2.1。

## 3. 测试与门禁

- [x] 3.1 新增卡组件单测：不传 `seed` 时角度为默认值（AppCard 0.3、SketchCard -1.2）；传 `seed` 时等于 `sketchTiltAt(seed)` / `sketchToneAt(seed)`；`seed` 与显式 `tilt` 同时传时显式值生效；验证：`npm test` 通过。
- [x] 3.2 全量门禁；验证：`npm run typecheck` + `npm run lint`（改动文件 0 error）+ `npm test` + `npm run lint:styles` + `npm run lint:lines` 通过。
- [x] 3.3 规格校验；验证：`openspec validate sketch-card-seed --strict` 通过。
