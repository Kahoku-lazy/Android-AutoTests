## MODIFIED Requirements

### Requirement: 任务创建按工作流种类切换输入

任务创建弹窗 MUST 根据所选工作流的 `kind` 切换输入，MUST NOT 用同一套字段硬套所有工作流：

- `ui_automation`：选择平台用例，并 MUST 选择一台可用设备；每条勾选的用例 MUST 各自建一个任务，任务按勾选顺序创建并进入该设备的 FIFO 队列，一条跑完再拉起下一条，MUST NOT 把多条用例合成一个任务；
- `case_authoring` / `requirement_breakdown`：上传文档材料，MUST NOT 要求设备。

提交 MUST 复用 `/api/tasks/submit/`，把工作流编号、所选用例或文档、设备写入 `Task`；提交成功后任务清单 MUST 立即出现这批任务。`sop` 任务 MUST 钉住创建时的发布版本；`goal/team` 任务 MUST NOT 钉版本，运行读最新发布版本。

#### Scenario: UI 自动化选用例与设备

- **WHEN** 用户选择一条 `ui_automation` 工作流并选择 2 条平台用例和一台设备
- **THEN** 提交成功，任务清单出现 2 个任务
- **AND** 每个任务带自己的工作流编号、用例身份与设备

#### Scenario: 多选用例各自排队

- **WHEN** 用户按「用户登录、用户登出」的顺序勾选两条用例并提交
- **THEN** 先生成「用户登录」的任务，再生成「用户登出」的任务
- **AND** 同一设备上只有一条在跑，前一条收尾后才拉起下一条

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
