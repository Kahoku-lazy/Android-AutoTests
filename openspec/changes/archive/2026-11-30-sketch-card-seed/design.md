## 上下文

两个卡组件已经有 `tone` / `tilt`，问题不是「缺能力」，而是「调用点要写两遍推导函数」。把推导下沉到组件里，调用点只给序号。

## 决策

### 1. 用 `seed` 这个名字

`index` 与 Vue 的 `v-for` 别名冲突（`ProjectList.vue` 里正好就叫 `index`，模板里 `:seed="index"` 可读性最好）；`seed` 表达「同一个种子必得同一套配色与角度」，与 `sketchCard.ts` 的取模语义一致。

### 2. 优先级：显式 > seed > 组件默认

| 传参 | 结果 |
|---|---|
| `tone="var(--c-ops)"` | 用传入值 |
| `:seed="2"` | `sketchToneAt(2)` / `sketchTiltAt(2)` |
| 都不传 | 组件原有默认（`AppCard` 0.3°、`SketchCard` 配色 `var(--c-dashboard)` / -1.2°） |

为此要把 `tilt`（以及 `SketchCard` 的 `tone`）从 `withDefaults` 里挪到 computed：`withDefaults` 会让「没传」和「传了默认值」不可区分。

### 3. 两个组件都加，不抽共同基座

`AppCard` 是 `el-card` 包装、`SketchCard` 是自绘 `article`，除 `tone/tilt` 外没有共同语义。为这两行推导抽一个基座组件不划算；两边各加 6 行 computed 更直白。

### 4. `sketchCard.ts` 不动

`sketchToneAt` / `sketchTiltAt` 仍是对外导出的纯函数（`ProjectList` 的 `v-for` 里可能还有别的用途），本次只是把卡组件内部的调用接上。

## 风险与对策

| 风险 | 对策 |
|---|---|
| 默认值被改掉（`tilt` 挪出 `withDefaults` 容易漏） | 两个组件都保留原默认值常量，`seed` 与显式值都不传时走同一个常量；单测断言默认角度 |
| 调用点传了 `seed` 又传 `tilt`，语义混乱 | 明确「显式优先」，并在 design 里写死优先级 |

## 迁移顺序

1. `AppCard` 加 `seed`（仪表盘 4 处随后迁移）。
2. `SketchCard` 加 `seed`（项目列表 1 处随后迁移）。
3. 两个调用方删掉推导导入。
4. 门禁：typecheck / lint / vitest / 风格门禁。

## 验证口径

- `npm run typecheck`、`npm run lint`（改动文件）、`npm test`、`npm run lint:styles`、`npm run lint:lines`
- 单测：卡组件在「不传 seed」「传 seed」「seed + 显式 tilt」三种情况下的角度与色值
