## MODIFIED Requirements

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
