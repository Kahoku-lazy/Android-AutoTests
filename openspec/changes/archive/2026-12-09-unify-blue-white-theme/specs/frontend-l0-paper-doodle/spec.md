## REMOVED Requirements

### Requirement: L0 paper background is solid warm white

**Reason**: 全站主题从纸黄迁移到蓝白/浅薄荷，工作台画布不再使用暖白纸面。

**Migration**: 工作台页面改用新增的 `L0 canvas is solid blue-green tinted`；登录页继续保留暖白纸面，作为唯一例外。

## ADDED Requirements

### Requirement: L0 canvas is solid blue-green tinted

文档根（`html` / `body` / `#app` 所在视口画布）在工作台页面 SHALL 使用纯平的蓝绿混合浅色 `#f3fbfa`（蓝 11% + 绿 11% + 白 78%）；MUST NOT 使用点阵、横线本、网格纹理，MUST NOT 再保留右下角绿色径向渐变。登录页 MUST 保持现有暖白横线本，不随本需求变化。

#### Scenario: 工作台视口显示蓝绿画布

- **WHEN** 用户打开带侧栏的工作台页面（知识库 / 串口 / 用例 / 报告查看）
- **THEN** 主内容画布为 `#f3fbfa` 纯平色，无暖黄色、无绿色径向、无点阵纹理

#### Scenario: 登录页保留暖白横线本

- **WHEN** 未登录用户打开 `/login`
- **THEN** 页面仍为暖白纸面与横线本纹理，画布与字号不发生视觉变化

#### Scenario: 内层滚动容器不叠第二层纸纹

- **WHEN** 页面内容超出视口
- **THEN** 内层滚动容器背景透明，不叠加第二层点阵或纸纹，滚动仍发生在既有容器内
