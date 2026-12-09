# 前端相关术语约定

> 只用于对齐说法：说到下列卡片时，指代如下。样式与实现见 [cards.md](../../skills/doodle-craft/references/components/cards.md)。

1. 便签卡片01 是 居中排版的单指标便签卡
2. 日历卡片02 是 顶部钉图钉、整卡可点跳转的入口指标卡
3. 表单卡片03 是 一卡多行多列的单据 / 台账卡
4. 目录卡片04 是 可进、可删、带计数的资源目录入口卡
5. 助手卡片05 是 一卡一色、带图钉的 AI 助手名片
6. 工作流卡片06 是 带胶带、标「执行 → 验收」的工作流名片
7. 日志卡片07 是 对话页一轮一张、带胶带的运行日志卡
8. 命中卡片08 是 知识库检索结果的命中条目卡
9. 登录卡片09 是 登录 / 注册页的手稿式登录卡

## 控件

- 组件池是 `shared/components/controls/` 下的 Pager / Chip / Search / Select / Seg；类池是 `shared/styles/controls.css` 的 `control-*`。
- 按键只有两种 tone：普通与危险；图标用 `control-key--icon`，尺寸用 `--sm` / `--lg`。
- 标签只有两种形态：`type` 方角、`status` 胶囊；类型 3 色（蓝/琥珀/墨），状态 4 色（蓝/绿/琥珀/红）。
- 表格只有 flat 一种皮肤。
- 卡片表面只有 `.surface`（+ dashed / sketch / flat），布局只有 `card--center/peer/info/step`，网格只有 `card-grid--five/auto`。
- 页签只有 `FilterTabs`：default / solid / boxed 三个 variant。
- 按键、标签、表格、分页、分段、页签的边界与私有例外登记见 [README.md](../../../frontend/src/shared/components/controls/README.md)。
