## Why

按键当前有 4 套实现、12 个变体（control-key 7、DoodleBtn 5、mini-btn、logout-btn、assistant 私有键、el-button），同一动作在不同页面外观不同。需求方要求全站只保留两种按键：普通（配置按钮样式）与危险（退出红色）。

## What Changes

- **BREAKING** 按键 tone 收敛为两种：普通、危险；删除 `control-key--primary/--grey/--save` 与 `DoodleBtn` 的 yellow/teal。
- 图标键作为普通键的图标形态（`control-key--icon`），尺寸用 `--sm/--lg` 修饰，不再新增 tone。
- `DoodleBtn` 改为输出 `control-key` 类，只映射普通/危险两种 tone。
- 迁移私有按钮：`assistant-card__action`、`mini-btn`、`logout-btn`、`error-state__btn`、`ConfirmButton` 的 el-button。
- 迁移剩余 `el-button`：侧栏退出、NotFound、登录/注册、ProjectList。
- 看板 `/dev/controls` 只展示普通/危险两种 tone + 图标 + 尺寸。

## 关联文档

无关联 PRD。需求方以截图明确「按键只需要两种」，属视觉规范收敛。

## Capabilities

### New Capabilities

- `frontend-button-tones`: 全站按键只允许普通/危险两种 tone，图标与尺寸作为修饰。

### Modified Capabilities

无。

## Impact

- 代码：`shared/styles/controls.css`、`shared/components/DoodleBtn.vue`、`shared/components/patterns/*`、`views/**`、`modules/**` 的按钮调用点。
- 工具链：`tests/controls.manifest.json`、`tests/check-style-gates.mjs`、`tests/check-unused-styles.mjs`、控件看板。
- 测试：按钮相关单测、694 条前端用例、1440/1280 截图。
