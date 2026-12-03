# 开关 `el-switch`

一句话：两态开关，圆角同样用左小右大的双值 `4px 8px`、`2px` 墨边，开态填薄荷绿 `#6bcb77`、关态填浅灰 `#c9cacc`，不带硬偏移影。

## 结构

- 外层 `.el-switch`：承载禁用态与开态标记，开态时带选中类名
- 轨道 `.el-switch__core`：承载圆角、墨边与开 / 关底色
- 滑块 `.el-switch__action`：在轨道内左右移动，尺寸沿用组件出厂
- 可选两侧文字 `.el-switch__label`：不属于轨道几何的一部分

## 尺寸与取值

| 维度 | 取值 |
| --- | --- |
| 轨道圆角 | `4px 8px` |
| 轨道边框 | `2px solid #1e1e24` |
| 轨道宽度 / 高度 | 来源未另设，沿用组件出厂 |
| 滑块尺寸 | 来源未另设，沿用组件出厂 |
| 阴影 | 不加硬偏移影 |
| 默认（关） | 底 `#c9cacc`、框 `2px solid #1e1e24`、圆角 `4px 8px` |
| 开 | 底 `#6bcb77`、框 `2px solid #1e1e24`、圆角 `4px 8px` |
| hover / focus / disabled | 来源只规定轨道几何与开 / 关底色，这三态沿用组件出厂 |

## 样式

```css
.el-switch .el-switch__core {
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: #c9cacc;
  box-shadow: none;
}

.el-switch.is-checked .el-switch__core {
  border-color: #1e1e24;
  background: #6bcb77;
}
```

## 变体

- 关态：底 `#c9cacc`、框 `2px solid #1e1e24`、圆角 `4px 8px`。
- 开态：底 `#6bcb77`、框 `2px solid #1e1e24`、圆角 `4px 8px`。
- 两态共用几何：圆角 `4px 8px` 与墨边宽度 `2px` 在开 / 关两态都不变，只有底色换。

## 实现注意

- 开 / 关两态底色必须成对覆盖，替掉组件默认的"开 = 主色 / 关 = 边框色"；只改开态会留下关态仍是边框色。
- 开态要同时写 `background` 与 `border-color`：组件的开态样式会把边框一起染成开态色，不补回就丢掉墨边。
- 圆角是双值 `4px 8px`，不要写成单值——它与输入框、分段控件同族，改一处就要三处一起看。
- 轨道尺寸沿用组件出厂，本样式只覆盖颜色与圆角；改宽度 / 高度会连带滑块位移距离。
