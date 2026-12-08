# frontend-size-tokens Specification

## Purpose

把界面的宽、高、最小/最大尺寸从裸 px 收口到素材库的 `--px-*` 原子，让尺寸与颜色一样可被门禁持续约束，同时保留 `%` / `vh` / `calc` 这类结构性尺寸。

## Requirements

### Requirement: 尺寸值只用 `--px-*` 表达

`width` / `height` / `min-width` / `min-height` / `max-width` / `max-height` / `flex-basis` 的 px 值 MUST 来自 `visual-materials.css` 的 `--px-*` 原子并以 `var()` 引用；消费样式 MUST NOT 写裸 px。函数（`min` / `max` / `calc`）内的 px 段同样 MUST 用原子表达，函数结构不变。

#### Scenario: 纯尺寸值走原子

- **WHEN** 某组件写 `width: 88px`
- **THEN** 该值 MUST 改为 `var(--px-88)`
- **AND** 素材库 MUST 存在该原子

#### Scenario: 函数内尺寸段走原子

- **WHEN** 某处写 `min(360px, 60vw)` 或 `calc(100vh - 180px)`
- **THEN** px 段 MUST 改为 `var(--px-360)` / `var(--px-180)`
- **AND** 函数名、百分比与视口单位保持不变

### Requirement: 结构性尺寸例外放行

纯 `%` / `vh` / `vw` / `vmin` / `vmax` / `fr` 的尺寸值，以及只由这些单位与 `var()` 组成的 `min()` / `max()` / `calc()` MUST 视为结构性尺寸，不进入尺寸字面量计数，也 MUST NOT 被替换为 `--px-*`。

#### Scenario: 百分比宽度不计数

- **WHEN** 某处写 `width: 55%` 或 `max-height: 60vh`
- **THEN** 门禁不计入尺寸字面量，样式保持原样

#### Scenario: 结构性 calc 不计数

- **WHEN** 某处写 `calc(100vh - var(--px-180))`
- **THEN** 门禁不计入尺寸字面量

### Requirement: 尺寸基线与门禁

`style.css` 与消费样式的裸 px MUST 由门禁守住：批 6d 覆盖 `style.css` 中的原始色/px；批 8 的尺寸计数基线 MUST 降为 0（仅结构性值除外），基线更新后新增任一裸 px 尺寸即失败。

#### Scenario: 新增裸尺寸被阻断

- **WHEN** 某文件新增 `width: 7px` 且素材库无 `--px-7`
- **THEN** `npm run lint:styles` MUST 以非 0 退出

#### Scenario: 皮肤层不再藏裸 px

- **WHEN** 扫描 `style.css`
- **THEN** 裸 px 命中数为 0（结构性单位除外）
