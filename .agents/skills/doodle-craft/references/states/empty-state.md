# 空态 `EmptyState` `.empty-state`

取数成功但没有任何内容时那块留白：一枚半透明 emoji 图标 + 一行粗说明 + 一行灰提示，无框无底、整体居中。识别点是「干净到只剩字」。

## 结构

- 容器 `.empty-state`：无框，靠内边距撑开，内容居中
- `.empty-state__icon`：emoji 图标
- `.empty-state__text`：主说明
- `.empty-state__hint`：补充提示
- `default` 插槽：放 CTA，一个出口动作

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 容器框 | 无（`border: 0`） |
| 容器内边距 | `48px 24px` |
| 对齐 | 居中，图标 / 主说明 / 提示 / CTA 竖排 |
| 图标尺寸 | `40px` |
| 图标透明度 | `0.5` |
| 主说明字号 / 字重 | `16px` / `700` |
| 提示字号 / 色 | `20px` / `#6b6b74` |
| CTA | `default` 插槽 |

## 样式

```css
.empty-state {
  border: 0;
  padding: 48px 24px;
  text-align: center;
}
.empty-state__icon {
  font-size: 40px;
  opacity: 0.5;
}
.empty-state__text {
  font-size: 16px;
  font-weight: 700;
}
.empty-state__hint {
  font-size: 20px;
  color: #6b6b74;
}
```

## 变体 / 状态

- **无 CTA**：只留图标 + 主说明 + 提示，纯陈述
- **有 CTA**：`default` 插槽放一枚动作键，仍居中，与提示行同列
- **图标可省**：空间极窄时只留两行字，居中与内边距不变

## 使用约束

- 只在**取数成功且确实为空**时出现；加载期间**不得**渲染空态（假空态）
- 取数失败走 [error-state.md](error-state.md)，不把失败画成空
- 文案说明「为什么空」；需要动作时用 `default` 插槽给一个出口，不给一排
- 无框无底：空态靠留白，不套卡片、不画虚线框
- 两档字号照写：主说明 `16px` / `700`，提示 `20px` / `#6b6b74`，不互换、不合并成一行
