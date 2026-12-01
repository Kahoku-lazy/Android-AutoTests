# device-management-skill Specification

## Purpose

让 AI 助手真正能操作平台设备：以技能包形式提供「查看 / 搜索 / 局域网连接 / 断开 / 激活」四个工具与一份操作说明，助手勾选该技能即同时获得说明与工具，且设备可见性沿用设备管理列表的规则。

## Requirements

### Requirement: 设备管理以技能声明的工具域形式暴露

系统 SHALL 提供 `device_pool` 工具域，显示名为「设备管理」，预设为「全部」与「只读」。该域 MUST 提供 `list_devices`、`connect_lan_device`、`disconnect_lan_device`、`activate_device` 四个函数；只读预设 MUST 只含 `list_devices`。该域 MUST 由设备管理技能通过 `tools` 声明挂载，MUST NOT 要求用户在「工具域」下拉里单独勾选。设备类工具 MUST 经设备池既有入口读写，MUST NOT 绕过设备池直接用底层连接命令，把没有登记的设备当成平台设备交给后续动作。

#### Scenario: 勾选技能即获得四个工具

- **WHEN** 助手勾选了设备管理技能
- **THEN** 运行时工具集含 `list_devices`、`connect_lan_device`、`disconnect_lan_device`、`activate_device`
- **AND** 助手的工具域勾选清单里不需要出现 `device_pool`

#### Scenario: 只读预设

- **WHEN** 技能声明 `device_pool` 的 `readonly` 预设
- **THEN** 运行时只挂 `list_devices`

### Requirement: 查看与搜索平台设备

`list_devices` MUST 支持按关键词与状态筛选，并 MUST 只返回该会话发起人有权看到的设备，可见性判定 MUST 与设备管理列表同一规则。关键词 MUST 不区分大小写地匹配设备名称、型号、序列号与可连地址；空关键词 MUST 返回全部可见设备。状态 MUST 支持在线、使用中与全部；收到未知状态 MUST 返回可读错误，MUST NOT 当作全部处理。每条结果 MUST 至少含 serial、状态、连接类型、可连地址、占用者与是否为当前设备。

#### Scenario: 按型号关键词搜索

- **WHEN** 助手以关键词 `h6810` 调用 `list_devices`
- **THEN** 结果只含名称、型号、序列号或地址命中该关键词的设备
- **AND** 关键词匹配不区分大小写

#### Scenario: 按状态筛选使用中设备

- **WHEN** 助手以状态「使用中」调用 `list_devices`
- **THEN** 结果只含状态为使用中的可见设备
- **AND** 每条结果带占用者

#### Scenario: 未知状态被拒绝

- **WHEN** 助手传入目录之外的状态值
- **THEN** 工具返回可读错误，不返回设备列表

#### Scenario: 不可见的锁定设备不出现

- **WHEN** 存在被其他用户锁定的局域网设备
- **THEN** 该设备不出现在本次会话的 `list_devices` 结果里

### Requirement: 局域网连接与首次配对

`connect_lan_device` MUST 校验设备地址为 IPv4 加端口，端口 MUST 在 1024 到 65535 之间；提供配对端口与配对码时 MUST 先配对再连接，二者必须同时提供，只提供其一时 MUST 拒绝并说明缺哪一项。连接成功后 MUST 返回 serial、型号、屏幕分辨率与连接类型；连接失败 MUST 返回可读原因，且设备列表 MUST NOT 出现该次尝试产生的新记录。

#### Scenario: 连接已配对过的设备

- **WHEN** 助手给出合法地址且不带配对信息
- **THEN** 系统直接连接该地址并返回设备信息
- **AND** 设备列表出现该设备

#### Scenario: 首次连接带配对码

- **WHEN** 助手同时给出地址、配对端口与配对码
- **THEN** 系统先完成配对再连接
- **AND** 返回连接成功后的设备信息

#### Scenario: 配对信息不完整被拒绝

- **WHEN** 助手只给出配对端口或只给出配对码
- **THEN** 工具返回可读错误，且不发起连接

#### Scenario: 地址非法被拒绝

- **WHEN** 助手给出的地址不是合法 IPv4 与端口
- **THEN** 工具返回可读错误，且不发起连接

#### Scenario: 连接失败不留下记录

- **WHEN** 连接请求失败（设备不可达或拒绝连接）
- **THEN** 工具返回失败原因
- **AND** 设备列表中不出现该次尝试的新设备记录

### Requirement: 断开与激活局域网设备

`disconnect_lan_device` MUST 只允许断开局域网连接设备，对 USB 设备 MUST 拒绝并说明原因；设备处于使用中 MUST 拒绝断开。`activate_device` MUST 把目标设备设为当前设备，设备处于使用中 MUST 拒绝激活。

#### Scenario: 断开局域网设备

- **WHEN** 助手对一台在线的局域网设备调用断开
- **THEN** 该设备从设备列表移除

#### Scenario: 使用中的设备不能被断开

- **WHEN** 助手对一台使用中的设备调用断开
- **THEN** 工具返回可读错误，设备保持原状

#### Scenario: USB 设备不能通过该工具断开

- **WHEN** 助手对一台 USB 设备调用断开
- **THEN** 工具返回可读错误，设备保持原状

#### Scenario: 激活设备成为当前设备

- **WHEN** 助手对一台在线且空闲的设备调用激活
- **THEN** 该设备成为当前设备
- **AND** 设备列表里该设备被标记为当前设备

### Requirement: 设备管理技能提供操作规则

设备管理技能 MUST 位于 `engines/backend_bridge/skills/platform/device-management/`，其中 `SKILL.md` 的 frontmatter MUST 含非空 `name: device-management`、`description`，以及 `tools` 声明 `device_pool` 的「全部」预设。正文 MUST 至少覆盖：先查看设备再连接、连接成功后用返回的 serial 执行后续动作、不要重复连接已经在线且属于本次目标的设备、配对码只用于首次配对、写操作前确认目标设备、连接不等于占用。正文 MUST NOT 假设技能本身可以直接执行设备动作。

#### Scenario: 技能声明并随勾选生效

- **WHEN** 助手勾选了 `device-management`
- **THEN** 模型经技能查看器读到的正文含上述六条规则
- **AND** 运行时同时挂载 `device_pool` 的四个工具

#### Scenario: 未勾选技能则两者都没有

- **WHEN** 助手没有勾选 `device-management`
- **THEN** 可用技能列表不含它
- **AND** 工具集不含 `device_pool` 的任何工具

### Requirement: 设备工具按会话发起人判可见性

新建助手会话时系统 MUST 记录发起人的登录用户标识，并以该标识调用设备池的可见性判定。发起人缺失的历史会话 MUST 按「无用户」处理，只能看到公共设备，且 MUST NOT 因缺少发起人而中断对话。

#### Scenario: 会话记录发起人

- **WHEN** 已登录用户新建一个助手会话
- **THEN** 该会话记录里带上该用户的标识

#### Scenario: 设备列表按发起人收窄

- **WHEN** 用户 A 在自己的会话里让助手查看设备
- **THEN** 结果与用户 A 在设备管理页看到的设备一致
- **AND** 不含被用户 B 锁定的局域网设备

#### Scenario: 历史会话没有发起人

- **WHEN** 发起人缺失的历史会话调用设备工具
- **THEN** 工具按无用户身份返回公共设备，不中断对话

### Requirement: 设备能力经注入进入引擎工具

设备池读写能力 MUST 由后端在装配助手时注入给引擎侧工具，引擎侧设备工具模块 MUST NOT 依赖 Django 或后端业务模块。未注入设备能力时，工具 MUST 返回可读的不可用提示，MUST NOT 抛出让对话中断的未捕获异常。

#### Scenario: 无 Django 环境可导入

- **WHEN** 在没有 Django 依赖的环境里导入引擎侧设备工具模块
- **THEN** 导入成功，不触发后端依赖

#### Scenario: 未注入时给出可读提示

- **WHEN** 设备能力未被注入而助手调用了设备工具
- **THEN** 工具返回可读的不可用提示
- **AND** 对话继续，不中断
