# 加载骨架 `SkeletonCard` `.skeleton-card`

页面取数途中占位的那摞灰条：无框无底的容器里躺几条圆角灰块。识别点是**纯灰块，没有流光**。

## 结构

- 容器 `.skeleton-card`：无框、无底，不画任何外框
- 容器内若干条 `.skeleton-card__bar`：`variant="card"` 档 4 条，`variant="list"` 档逐行一条
- 容器带 `role="status"` + `aria-label="加载中"`，读屏在加载期间读到一次状态

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 容器底 / 框 | 无（`background: none` / `border: 0`） |
| 骨架条圆角 | `4px 8px` |
| 骨架条灰值 | `rgba(0, 0, 0, 0.1)` |
| 骨架条条数 | `card` 档 4 条（默认）；`list` 档逐行 |
| 动效 | 减动效时 `animation: none` |
| 减动效触发 | `prefers-reduced-motion: reduce` |
| a11y | `role="status"` / `aria-label="加载中"` |

## 样式

```css
.skeleton-card {
  background: none;
  border: 0;
}
.skeleton-card__bar {
  border-radius: 4px 8px;
  background: rgba(0, 0, 0, 0.1);
}
@media (prefers-reduced-motion: reduce) {
  .skeleton-card__bar {
    animation: none;
  }
}
```

## 变体 / 状态

- **`card`（默认）**：4 条，卡片 / 分区级内容的占位
- **`list`**：逐行一条，列表 / 表格级内容的占位
- **减动效**：命中 `prefers-reduced-motion: reduce` 时关掉 animation，灰块静态呈现
- **加载结束**：整块换成真内容，或换成空态；骨架不留在页面上
- **加载失败**：换成失败态，不继续铺骨架

## 使用约束

- **页面级取数**在途一律用它；加载期间**不得**渲染空态（假空态）
- 骨架条是**纯灰块，没有流光**：不写 shimmer、不写渐变扫光
- **禁用**全屏 spinner、模块私有 shimmer / `__loading` 容器、裸 `el-skeleton`
- 弹窗 / 抽屉 / 面板内的**原地**异步（保存、加载子内容）用 `v-loading`；表格加载走 `AppTable` 的 `loading`。三态共享件只管页面级取数，两者不混用
- 失败换 [error-state.md](error-state.md)，成功但为空换 [empty-state.md](empty-state.md)
