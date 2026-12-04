## Why

运营后台账号抽屉在 2026-12-03 的验收里改了三处：用户名要压得住下面的信息、权限与状态要做成更小的标签、三个动作键从手稿虚线统一成实线矩形。这些改动落在代码里，但已归档的 `ops-user-console` 只写了列表页，抽屉没有任何成文口径——不补就是代码与规范各说一套。

## What Changes

- 新增要求「账号详情抽屉的身份区与动作键」：
  - 用户名 20 → **24px 半粗**，作为抽屉内的唯一视觉锚点；
  - 权限与状态 chip 用 **14px**（`--app-size-14`，本轮刚登记的档位）+ 2px 墨边 + 直角 2px，上下内距收到 `--ops-chip-pad-y`；
  - 三个动作键由手稿虚线改为**实线矩形**（2px 墨边、`--radius-rect`、16px 常规字重、静息无影）；停用=红字红边、重置=白底墨字、设为运营=黄底墨边；hover 变黄、active 撤影、禁用=淡灰边灰字。
- 明确边界：抽屉壳（边框 / 圆角 / 背景）仍来自 `style.css` 的全局皮肤，模块 MUST NOT 私写。

## 关联文档

无 PRD 编号。需求入口为 2026-12-03 会话验收结论；改前改后的形态见对话内截图。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `ops-user-console`: 新增「账号详情抽屉的身份区与动作键」要求（此前该能力只覆盖列表页）。

## Impact

- 前端页面：`frontend/src/modules/ops-console/components/OpsUserDrawer.vue`
- 前端令牌：`frontend/src/shared/styles/tokens/ops-console.css`（`--ops-chip-pad-y` 等既有令牌复用）
- 不涉及后端、接口与数据结构
