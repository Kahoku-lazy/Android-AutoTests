## Context

需求方以两张截图指定两种按键：AI 助手卡片的「配置」（普通）与侧栏「退出」（危险）。当前有 `control-key` 7 变体、`DoodleBtn` 5 变体、`mini-btn`、`logout-btn`、`assistant-card__action`、`error-state__btn` 与 8 处 `el-button`。动机见 proposal.md - Why。

## Goals / Non-Goals

**Goals:**

- 全站按键只有普通 / 危险两种 tone。
- 图标与尺寸作为修饰，不新增语义色。
- 私有按钮与业务 `el-button` 清零。

**Non-Goals:**

- 不改按钮文案、点击行为与布局位置。
- 不合并分段控件（`ControlSeg`）、页签（`FilterTabs`）与图标链接。
- 不引入新组件库或新的手绘风格。

## Decisions

### 1. 继续用类池做唯一样式来源

`shared/styles/controls.css` 的 `.control-key` 扩展为两种 tone：

- 普通：30px 高、1px 描边、2px 圆角、浅色底、xs 加粗，hover 上浮 + 2px 阴影。
- 危险：红底、2px 深色描边、2px 圆角、浅色文字、常驻 2px 阴影，hover 3px 阴影。

备选：新建 `AppButton` 组件。否决：纯视觉包装违反既有「无状态只给类」规范，且会替换 100+ 调用点。

### 2. DoodleBtn 保留组件名，内部委托给类池

`DoodleBtn` 继续作为表单/弹窗按钮入口，但模板改为 `class="control-key"`，tone 只映射普通/危险，删除自身 `<style>`。调用点无需全部重写。

### 3. 图标与尺寸用修饰类

- `control-key--icon`：32×32 方形图标键，普通 tone。
- `control-key--lg`：分页/大号场景。
- 新增 `control-key--sm`：KPI 卡片等紧凑场景，替换 `mini-btn`。

### 4. 迁移顺序

1. 类池两种 tone + 修饰类。
2. DoodleBtn 委托、yellow/teal 映射普通。
3. 私有按钮：assistant、mini、logout、error-state、ConfirmButton。
4. el-button：侧栏、NotFound、登录/注册、ProjectList。
5. 看板、manifest、门禁、测试、截图。

## 模块防火墙自检

只改 `frontend/`，不触碰后端 App、跨 App import、数据库写入与计费口径。

## Risks / Trade-offs

- [视觉回归] 全站按钮高度/描边变化 → 逐页 1440/1280 截图；先合并批次再统一验收。
- [主次操作失去颜色区分] 普通 tone 全部同色 → 用文案与位置表达主次，必要时危险 tone 表达破坏性。
- [el-button 替换破坏表单校验/加载态] → 替换时保留 `type="submit"`、`disabled`、`loading` 等价语义。
- [测试断言旧类名] → 全仓搜 `control-key--primary`、`doodle-btn--yellow` 等并同步。

## Migration Plan

1. 改类池与 DoodleBtn；构建通过。
2. 脚本批量替换 tone 变体，人工复核语义。
3. 迁移私有按钮与 el-button。
4. 看板与文档更新，跑门禁与 694 条单测。
5. 回滚：按批次 revert；旧类名在第一批保留一版别名（标记 deprecated）。

## Open Questions

无。
