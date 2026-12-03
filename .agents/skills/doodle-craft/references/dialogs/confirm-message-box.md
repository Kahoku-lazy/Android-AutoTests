# 确认框 `ElMessageBox`

盖在页面之上、只问一句话就走的最小浮层：框 + 标题 + 一句影响面文案 + 底部「取消 / 确认」两枚按钮。删除、清空一类不可逆操作统一走它，不另造确认界面。

## 结构

- 弹窗框 → 标题 → 影响面文案 → 底部「取消 / 确认」两枚按钮
- `type` 默认 `warning`，不逐处改写
- 可以包成 `ConfirmButton`：`doodle=true` 时渲染成 `DoodleBtn tone="danger"`（见 [confirm-button.md](../buttons/confirm-button.md)）

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 组件 | `ElMessageBox` |
| `type` 默认值 | `warning` |
| 危险按钮底色 | `#f56b6a` |
| 危险按钮字色 | `#b23838`（深字） |
| 危险动作禁用色 | `#f7c948`（主色黄不许用在危险动作上） |
| 按钮顺序 | 取消在左、确认在右 |
| 文案必含 | 删什么、是否可撤销、进行中的任务是否受影响 |

## 样式

```css
.el-message-box .el-button--danger {
  background: #f56b6a;
  color: #b23838;
}
```

## 变体 / 状态

- **包装两支**：裸调 `ElMessageBox`；或包成 `ConfirmButton`（`doodle=true` → `DoodleBtn tone="danger"`）
- **语气**：`type` 默认 `warning`；不可逆动作用危险色按钮，不用主色黄
- **触发点**：删除、清空、批量移除等不可逆动作

## 约束

- 确认文案必须写清**影响面**：删什么、是否可撤销、进行中的任务是否受影响——只写「确定删除吗」不算
- 危险动作的按钮用红 `#f56b6a`、深字 `#b23838`，**不用**主色黄 `#f7c948`
- **禁止** `window.confirm`；也不许用 `alert` 顶替
- 确认框不另开私有皮肤，只把动作按钮压成危险色；浮层框皮肤见 [dialog.md](dialog.md)
- 确认框只承担一次判断，不塞表单字段；要填内容请用 [form-dialog.md](form-dialog.md)
