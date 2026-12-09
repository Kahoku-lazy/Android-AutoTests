# frontend-button-tones Specification

## Purpose

约束全站按键只使用普通与危险两种视觉 tone，图标与尺寸作为修饰，避免同一动作在不同页面出现多套外观。

## Requirements

### Requirement: 按键只有两种 tone

按键 MUST 只有普通与危险两种 tone。普通用于常规操作，危险用于删除、退出、取消等破坏性操作。系统 MUST NOT 新增 primary / grey / save / yellow / teal 等第三套语义色。

#### Scenario: 常规操作

- **WHEN** 页面需要一个「配置」「发布」「查看」类操作
- **THEN** 使用普通 tone，不出现主色、灰色、黄色、青色变体

#### Scenario: 破坏性操作

- **WHEN** 页面需要「退出」「删除」「取消任务」类操作
- **THEN** 使用危险 tone，红色填充 + 深色描边

### Requirement: 图标与尺寸是修饰而非新 tone

图标键 MUST 使用普通 tone 的图标形态（`control-key--icon`），尺寸 MUST 通过 `--sm` / `--lg` 修饰类表达；两者均不得引入新的语义色。

#### Scenario: 分页箭头

- **WHEN** 分页组件渲染上一页/下一页
- **THEN** 使用普通 tone 的图标键，尺寸由 `--lg` 控制

### Requirement: 按键实现唯一来源

全站按键 MUST 使用 `control-key` 类或 `DoodleBtn` 组件；`DoodleBtn` MUST 只输出这两种 tone。页面 MUST NOT 保留私有按钮皮肤（`mini-btn`、`logout-btn`、`assistant-card__action` 等），也 MUST NOT 直接使用 `el-button` 的业务按钮。

#### Scenario: 详情抽屉底部操作

- **WHEN** 抽屉需要「取消」「保存」两个键
- **THEN** 取消用危险 tone，保存用普通 tone，不使用 el-button 或私有类
