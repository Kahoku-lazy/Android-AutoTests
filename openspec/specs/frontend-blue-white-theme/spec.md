# frontend-blue-white-theme Specification

## Purpose

定义平台从纸黄主题迁移到蓝白/浅薄荷主题后的画布、表面、字号刻度与页面覆盖约束，确保所有生产路由及其弹窗、抽屉、页签都使用同一套视觉与字体规则，并可由自动门禁验证。

## Requirements

### Requirement: 主内容画布使用蓝绿混合的浅色底

工作台主内容区 SHALL 使用 `#f3fbfa`（蓝 11% + 绿 11% + 白 78%）作为纯平画布；MUST NOT 再使用暖白纸面（`#f3efe2` / `#f7f3e8`）或蓝绿双径向渐变。登录页 SHALL 保持现有暖白纸面，作为唯一登记例外。

#### Scenario: 工作台页面显示蓝绿画布

- **WHEN** 用户打开知识库、串口日志、用例管理或测试报告查看页
- **THEN** 卡片与表格之外的主内容画布为 `#f3fbfa`，无暖黄色、无绿色径向渐变

#### Scenario: 登录页保持现状

- **WHEN** 未登录用户打开 `/login`
- **THEN** 页面仍为现有暖白横线本，背景、卡片与字号均不发生视觉变化

### Requirement: 表面与控件使用蓝白配色

卡片、面板、表格与弹层的表面 MUST 为白色（`#ffffff`），描边 MUST 为 `#a2d1fe` 1px，浅底/表头 MUST 使用 `#eefaf7`；主行动 MUST 为 `#4660c6` 实心（白字），聚焦 MUST 为 `#60a5fa` 边框加 `#cbe8fd` 3px 外环。MUST NOT 再出现纸黄填充、2px 墨黑描边或 3–4px 彩色硬阴影。输入框与下拉 MUST 为白底 + 1px `#a2d1fe`，聚焦态不得被全局 `!important` 覆盖。

#### Scenario: 卡片与表格表面转白

- **WHEN** 用户打开用例管理、知识库或报告查看页
- **THEN** 卡片与表格为白面 + 1px 浅蓝描边，无纸黄底色与黑色硬阴影

#### Scenario: 弹窗输入不再纸黄

- **WHEN** 用户打开新建项目、模块编辑或串口端口弹窗
- **THEN** 输入框/文本域为白底 + 1px 浅蓝描边，聚焦为蓝色外环

### Requirement: 全局字号刻度与角色映射

正文 SHALL 为 16px/400、行高 1.55；字号只允许出现 14 / 16 / 18 / 20 / 24 / 32 px（42 / 48 仅限数字/装饰）。表头 SHALL 为 16px/400 且 `letter-spacing` 为 0、不得使用 uppercase；卡片标题 SHALL 为 20px；设备名与评测行 SHALL 为 16px/700；元信息、标签、胶囊、计数与筛选页签 SHALL 为 14px/400；按键与表单标签、输入 SHALL 为 16px/400。**字重口径**：页面正文只有标题档（页头标题、区块标题、表格分组行）允许加粗，正文、标签、胶囊、按键、页签 MUST 保持常规档（400）。20px MUST NOT 用于正文、行标题或工具条标签。

#### Scenario: 页面正文与标题层级正确

- **WHEN** 检查任意生产页面的可见文本
- **THEN** 正文字号 16px、卡片标题 20px、表头 16px、元信息 14px、标签与胶囊 14px、按键 16px
- **AND** 不存在小于 14px 的正文

#### Scenario: 子页字号与页面一致

- **WHEN** 打开任意 `FormDialog` 或 `DetailDrawer`
- **THEN** 弹窗/抽屉正文与表单标签为 16px、输入 16px，正文不得为 14px

#### Scenario: 中文表头无额外字距

- **WHEN** 检查任意数据表格的表头
- **THEN** 计算字号为 16px、`font-weight` 为 400、`letter-spacing` 为 0
- **AND** 没有 uppercase 变换造成的排版异常

#### Scenario: 只有标题加粗

- **WHEN** 遍历任意生产页面的页面正文（不含覆盖层；`FormDialog` / `DetailDrawer` / `ConfirmDialog` 等覆盖层按 `frontend-overlay-theme` 自己的两档口径判）
- **THEN** 计算 `font-weight` 大于 400 的元素只出现在页头标题、区块标题与表格分组行
- **AND** 胶囊、按键、筛选页签、计数与表格正文的计算 `font-weight` 均为 400

### Requirement: 全量页面与子页纳入 surface manifest

变更 SHALL 在 `frontend/tests/surfaces.manifest.json` 登记 15 条生产路由与 22 个子页/浮层的打开方式；自动门禁 SHALL 逐条打开并断言：除登录页外无纸底、字号属于允许集合、表头无字距、输入/弹窗为白底蓝线。未登记的路由或子页 SHALL 视为失败。

#### Scenario: manifest 覆盖完整

- **WHEN** 对比 `router.ts` 的生产路由与 `FormDialog` / `DetailDrawer` / Notice/Confirm / 页面页签清单
- **THEN** manifest 覆盖 15 条路由与 22 个子页，无漏项

#### Scenario: 纸底或越界字号使门禁失败

- **WHEN** 任一登记页面出现纸黄背景、20px 正文或 14px 正文
- **THEN** `npm run test:surfaces` 失败并指出路由、选择器与实际值

#### Scenario: 登录页豁免可验证

- **WHEN** 门禁扫描 `/login`
- **THEN** 登录页按 manifest 豁免，不产生纸底失败，同时输出零 diff 截图
