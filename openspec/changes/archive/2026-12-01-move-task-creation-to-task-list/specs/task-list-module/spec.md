## ADDED Requirements

### Requirement: 任务清单是任务创建入口

`/tasks` MUST 提供「新建任务」入口，任务创建弹窗 MUST 先选一条**已发布**工作流，再进入本次执行的输入。平台助手 MUST NOT 再提供直接创建任务的弹窗、提交动作或任务导航入口；工作流卡 MUST NOT 出现任务按钮或任务链接。

工作流选项 MUST 只返回已发布工作流，MUST NOT 返回草稿或未发布工作流；选项至少 MUST 包含工作流编号、名称、种类与编排方式。服务端 MUST 在提交时再次校验工作流已发布，MUST NOT 只依赖前端过滤。

#### Scenario: 任务清单出现新建任务

- **WHEN** 用户打开 `/tasks`
- **THEN** 页面出现「新建任务」入口
- **AND** 点击后出现任务创建弹窗

#### Scenario: 工作流卡没有任何任务入口

- **WHEN** 用户打开 `/ai-assistant` 并查看工作流卡
- **THEN** 卡内没有任务按钮、任务链接或任务弹窗入口
- **AND** 从卡片上无法发起任务

#### Scenario: 草稿工作流不可选

- **WHEN** 任务创建弹窗加载工作流选项，且平台存在草稿和已发布工作流
- **THEN** 下拉只出现已发布工作流
- **AND** 直接向提交接口提交草稿工作流编号时返回可读的 400，且不创建任务

#### Scenario: 没有已发布工作流时的空态

- **WHEN** 平台没有任何已发布工作流
- **THEN** 弹窗说明“还没有可执行的工作流”，不展示空下拉
- **AND** 提供去平台助手配置工作流的入口

### Requirement: 任务创建按工作流种类切换输入

任务创建弹窗 MUST 根据所选工作流的 `kind` 切换输入，MUST NOT 用同一套字段硬套所有工作流：

- `ui_automation`：选择平台用例或本地 YAML，并 MUST 选择一台可用设备；
- `case_authoring` / `requirement_breakdown`：上传文档材料，MUST NOT 要求设备。

提交 MUST 复用 `/api/tasks/submit/`，把工作流编号、用例/YAML 或文档、设备写入 `Task`；提交成功后任务清单 MUST 立即出现该任务。`sop` 任务 MUST 钉住创建时的发布版本；`goal/team` 任务 MUST NOT 钉版本，运行读最新发布版本。

#### Scenario: UI 自动化选用例与设备

- **WHEN** 用户选择一条 `ui_automation` 工作流并选择 2 条平台用例和一台设备
- **THEN** 提交成功，任务清单出现新任务
- **AND** 任务记录带工作流编号、用例身份与设备

#### Scenario: 材料类上传文档

- **WHEN** 用户选择一条 `case_authoring` 或 `requirement_breakdown` 工作流
- **THEN** 弹窗只要求上传文档材料
- **AND** 不要求选择设备和用例

#### Scenario: UI 自动化缺少设备不能提交

- **WHEN** 用户选择 `ui_automation` 工作流但没有选择设备
- **THEN** 提交被拒绝并给出可读原因
- **AND** 不创建任务

#### Scenario: sop 任务钉住发布版本

- **WHEN** 用户用一条已发布 `sop` 工作流创建任务
- **THEN** 任务记录保存创建时的 `release_version`
- **AND** 后续再发布该工作流不改变这条任务的运行版本

#### Scenario: goal/team 不钉版本

- **WHEN** 用户用一条已发布 `goal` 或 `team` 工作流创建任务
- **THEN** 任务记录不保存 `release_version`
- **AND** 运行时读取该工作流最新发布版本
