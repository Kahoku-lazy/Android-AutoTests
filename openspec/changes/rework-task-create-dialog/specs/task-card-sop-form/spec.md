## ADDED Requirements

### Requirement: 新建任务弹窗只有一个用例来源

新建任务弹窗 SHALL 包含工作流、用例输入区与设备三项：工作流 MUST 单选，候选 MUST 只来自已发布工作流。用例输入 MUST 只有平台用例一种来源：弹窗 MUST 提供「自动化项目 → 用例」选择器（用例可多选），MUST NOT 提供本地 YAML 上传入口，MUST NOT 要求选择用例文件。切换工作流时 MUST 清空已选用例与已选设备。UI 自动化工作流 MUST 至少选中 1 条用例并选定设备；材料类工作流 MUST 上传文档材料，MUST NOT 要求设备与用例。字段缺失时提交按钮 MUST 置灰并写明缺少哪一项。

#### Scenario: 只出现平台用例选择器

- **WHEN** 用户选中一条 UI 自动化工作流
- **THEN** 弹窗出现自动化项目与用例选择器
- **AND** 不出现用例来源切换，也不出现 YAML 上传入口

#### Scenario: 换工作流清空上一次的选择

- **WHEN** 用户选了 3 条平台用例与一台设备，随后换了另一条工作流
- **THEN** 已选用例与设备被清空
- **AND** 提交按钮回到不可用

#### Scenario: 未选用例时不能提交

- **WHEN** 用户选好工作流与设备，但未选中任何用例
- **THEN** 提交按钮置灰，并写明缺的是用例

### Requirement: 弹窗提交载荷固定为平台用例

提交时前端 MUST 以 multipart 发送 `title`、`workflow_id`、`case_source`（固定为 `platform`）、`case_ids`（JSON 数组字符串）与 `device_serial`。MUST NOT 发送 `config` 文件、`case_title`、`goal` 或 `documents`。设备下拉 MUST 展示可连地址（有型号时附带型号）。选中 USB 设备时 `device_serial` MUST 为该 USB 序列号；选中局域网设备时 `device_serial` MUST 为 `IP:端口`；提交值 MUST NOT 是从 `_adb-tls-connect._tcp` 别名拆出的硬件序列号。

#### Scenario: 平台用例的提交字段

- **WHEN** 用户选择 2 条平台用例与一台设备后提交
- **THEN** 请求体含 title、workflow_id、case_source=platform、case_ids 数组与 device_serial
- **AND** 请求体不含 config 文件与 case_title

#### Scenario: USB 设备提交序列号

- **WHEN** 用户选择地址为 `R5CT62RH88F` 的设备并提交
- **THEN** 请求中的 device_serial 为 `R5CT62RH88F`

#### Scenario: 局域网设备提交 IP 与端口

- **WHEN** 用户选择地址为 `192.168.35.57:39569` 的设备并提交
- **THEN** 请求中的 device_serial 为 `192.168.35.57:39569`

## REMOVED Requirements

### Requirement: 新建任务弹窗按用例来源提交

**Reason**: 用例来源只剩平台用例，来源切换与本地 YAML 上传整体下线。

**Migration**: 由「新建任务弹窗只有一个用例来源」取代；历史 YAML 任务仍可在任务清单查看，提交接口继续接受 `config` 文件，只是前端不再发送。

### Requirement: 弹窗提交载荷按用例来源区分

**Reason**: 不再区分来源，载荷固定为平台用例。

**Migration**: 由「弹窗提交载荷固定为平台用例」取代。
