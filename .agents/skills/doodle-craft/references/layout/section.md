# 页面级分区 `.doc-section`

正文层里带标题的一大段内容边框：纸底、2.5px 墨框、`6px 10px` 圆角、24px 内距，右下一点极淡的硬影。它把「一块内容」画在纸面上，不用卡片外形冒充分区。

## 结构

- `.doc-section` › `.doc-section__header` › `.doc-section__title`（可选 `.doc-tag`）+ 可选提示 `.doc-section__label` + 分区内容
- `.doc-section__header` 两端对齐、可换行；标题在左，动作/标签在右
- 分区内部的卡片网格另见 [app-card.md](../cards/app-card.md)

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 底色 | `#f7f3e8` |
| 外框 | `2.5px solid #1e1e24` |
| 圆角 | `6px 10px` |
| 内距 | `24px` |
| 阴影 | `2px 2px 0 rgba(0, 0, 0, 0.04)` |
| 定位 | `position: relative` + `z-index: 1` |
| 标题 | `16px` / `700` / `#1e1e24` |
| 提示文案 | `20px` / `500` / `#6b6b74`，外边距 `8px 0 24px` |
| 头部间距 | `gap: 12px`，下外边距 `4px` |
| 标签 `.doc-tag` | 内距 `2px 8px`、`1.5px` 墨框、圆角 `3px 6px`、字 `16px` / `700`、不透明度 `0.6` |

## 样式

```css
.doc-section {
  position: relative;
  z-index: 1;
  background: #f7f3e8;
  border: 2.5px solid #1e1e24;
  border-radius: 6px 10px;
  padding: 24px;
  box-shadow: 2px 2px 0 rgba(0, 0, 0, 0.04);
}
.doc-section__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 4px;
}
.doc-section__title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  font-size: 16px;
  font-weight: 700;
  color: #1e1e24;
}
.doc-section__label {
  margin: 8px 0 24px;
  font-size: 20px;
  font-weight: 500;
  color: #6b6b74;
}
.doc-tag {
  padding: 2px 8px;
  border: 1.5px solid #1e1e24;
  border-radius: 3px 6px;
  background: #f7f3e8;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 700;
  opacity: 0.6;
}
```

## 变体 / 状态

- **有提示 / 无提示**：`.doc-section__label` 可选，缺省时头部与内容直接相接
- **带标签**：标题右侧挂 `.doc-tag`（半透明墨框小签），不是按钮、不可点
- **头部换行**：动作多时头部 `flex-wrap` 换行，标题不缩字
- **分区嵌套**：分区内部用卡片网格（见 [app-card.md](../cards/app-card.md)），不再套第二层 `.doc-section`

## 约束

- **不要**用 `AppCard` 当分区外壳：卡片是内容件，分区是版式件，圆角与硬影不是一套
- 阴影只有 `2px 2px 0 rgba(0, 0, 0, 0.04)` 这一档极淡的，不加粗硬影
- 分区是页面级的整段容器，一节只包一段主题；一个分区里横向排多个分区请改用卡片网格
- 区块之间靠外边距分隔，不靠给分区加背景色深浅或虚线
