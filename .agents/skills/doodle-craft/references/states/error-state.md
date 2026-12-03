# 取数失败态 `ErrorState` `.error-state`

取数失败时顶在内容位的那块浅红告示：浅桃红底 + 桃粉描边 + 对称圆角 + **无阴影**，配一枚纸底墨框的重试键。识别点是「比周围低一层、没有硬影」。

## 结构

- 容器 `.error-state`：浅底 + 描边 + 圆角，不投影
- 容器内 `.error-state__text`：一句失败说明
- 容器内 `.error-state__btn`：重试键，只有一个动作
- 容器带 `role="alert"`：失败一出现就播报，不等用户摸到

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 容器底 | `#ffe9e8` |
| 容器框 | `2px solid #ffb5a7` |
| 容器圆角 | `6px 10px` |
| 容器阴影 | 无（`box-shadow: none`） |
| 文字色 | `#b23838` |
| 文字字号 / 字重 | `20px` / `600` |
| 重试键底 | `#f7f3e8` |
| 重试键框 | `2px solid #1e1e24`（墨框） |
| 重试键 hover 底 | `#fcdc6b` |
| 重试键 hover 位移 | `translate(1px, 1px)` |
| a11y | `role="alert"` |

## 样式

```css
.error-state {
  background: #ffe9e8;
  border: 2px solid #ffb5a7;
  border-radius: 6px 10px;
  box-shadow: none;
}
.error-state__text {
  color: #b23838;
  font-size: 20px;
  font-weight: 600;
}
.error-state__btn {
  background: #f7f3e8;
  border: 2px solid #1e1e24;
}
.error-state__btn:hover {
  background: #fcdc6b;
  transform: translate(1px, 1px);
}
```

## 变体 / 状态

- **失败已定**：浅桃红底 + 桃粉描边 + 无阴影，静止不动
- **重试键 hover**：底 `#fcdc6b` + `translate(1px, 1px)`，是往下沉而不是往上抬
- **重试键 focus**：保留可见焦点环，键盘能落到唯一的动作上
- **重试在途**：键转禁用 / 加载态，容器本身不变色、不消失

## 使用约束

- 只在**取数失败**时出现：加载中走 [loading-skeleton.md](loading-skeleton.md)，加载成功但为空走 [empty-state.md](empty-state.md)，三者不互相顶替
- **禁用**白屏，**禁用**用 `el-alert` 顶替错误态（那条只用于内联告警块，见 [toast-message.md](toast-message.md)）
- 必须带重试入口：没有重试键的失败态等于死路
- 文案只说「这次没取到」并给「重试」这一个动作；不写「暂无数据」——那是空态的说法
- 容器不投影：它是要陷进纸面的一块告示，不是浮起来的卡片
