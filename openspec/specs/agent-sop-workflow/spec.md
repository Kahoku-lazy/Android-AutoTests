# agent-sop-workflow Specification

## Purpose

把设备检查的步骤输入装配成可运行流程，并用调用方已经启动的执行角色与验收角色推进这次运行。角色自身的提示词、工具和技能保持在角色侧。

## Requirements

### Requirement: Step input names the milestone and the required outcome

工作流 MUST 把每一步的输入收成两项：`subject` 是执行角色这一步要做的动作，`description` 是验收角色这一步要核对的结果。缺少任一项，或步骤列表为空时，MUST 拒绝装配。装配完成后，交给执行角色的步骤提示 MUST 包含该步 `subject`，且 MUST NOT 包含该步 `description`。交给验收角色的步骤提示 MUST 包含该步 `description`，且 MUST NOT 包含该步 `subject`。驳回后的重试说明只追加给执行角色。

把用例编译成步骤时，`subject` MUST 取该步动作本身：去掉「动作：」前缀，并把换行与连续空白压成单个空格。`subject` MUST NOT 拼接用例标题，MUST NOT 拼接步骤序号。用例标题 MAY 写进 `description` 的首行（形如 `用例：<标题>`），MUST NOT 占用 `subject`。

#### Scenario: A complete step is accepted

- **WHEN** 调用方提交至少一步，且每一步同时给出动作和要核对的结果
- **THEN** 装配成功，步骤顺序与提交顺序一致，动作与结果分别落在 `subject` 与 `description`

#### Scenario: An incomplete step is rejected

- **WHEN** 某一步缺少动作或缺少要核对的结果，或步骤列表为空
- **THEN** 装配失败，并且不产生可运行流程

#### Scenario: Each role is asked only its own text

- **WHEN** 一步的动作是「点击开关」，要核对的结果是「日志出现关闭成功」，并且这一步开始提问
- **THEN** 执行角色收到的步骤提示含有「点击开关」且不含「日志出现关闭成功」；验收角色收到的步骤提示含有「日志出现关闭成功」且不含「点击开关」

#### Scenario: 编译出的步骤 subject 就是动作

- **WHEN** 平台用例里某一步的动作是「删除快照」，该用例标题是「H705F 快照功能测试（UI 验证）」，这是第 3 步
- **THEN** 编译出的该步 `subject` 为「删除快照」
- **AND** `subject` 里不含用例标题，也不含 `第 3 步`

#### Scenario: 用例标题留在 description

- **WHEN** 同上一条
- **THEN** 该步 `description` 首行是「用例：H705F 快照功能测试（UI 验证）」
- **AND** 其后的动作、断言与页面锚点一条不少

### Requirement: Assembly uses the supplied roles

装配 MUST 使用调用方提供的角色工厂来构造每一步的角色：每推进一步 MUST 现建执行角色与验收角色实例，重试同一步 MUST 复用该步已建的那一对实例。跨步骤 MUST NOT 复用同一个执行者或验收者实例，也 MUST NOT 继承上一步的对话上下文。由于新实例没有历史，本次运行的开场输入（至少包含设备序列号）MUST 重放进**每一步**的执行者提示与验收者提示；MUST NOT 只交给第一步。装配 MUST NOT 替换角色的系统提示词、工具包或技能；实例的角色名与模型 MUST 由工厂决定，事件流与判决仍按角色名归集。角色工厂缺失或返回不可用对象时，装配 MUST 失败并说明是执行侧还是验收侧用不了。

#### Scenario: Started roles are bound to every step

- **WHEN** 执行角色工厂与验收角色工厂都能给出已启动的角色，并且步骤输入完整
- **THEN** 流程每一步都由该步现建的两个角色执行和验收，重试上限沿用本次装配给出的次数

#### Scenario: Instances are not shared across steps

- **WHEN** 一个含三步的流程开始运行
- **THEN** 三步各自持有不同的执行者与验收者实例，第二步开始时的上下文里没有任何第一步的对话内容

#### Scenario: Retry stays on the same instances

- **WHEN** 某一步第一次验收不通过、进入重试
- **THEN** 这次重试复用该步第一次开始时建的那一对实例，不重新构造角色

#### Scenario: Opening context reaches every step

- **WHEN** 本次运行的开场输入里给出了设备序列号
- **THEN** 每一步的执行者提示与验收者提示都含该序列号，第二步及之后的实例不必从历史里找它

#### Scenario: A role that has not started cannot be assembled

- **WHEN** 角色工厂缺失，或它给出的角色尚未启动
- **THEN** 装配失败，错误说明指向尚未启动的那个角色

### Requirement: The runner receives the assembled flow

运行入口 MUST 接收已经装配好的流程，而不是未处理的步骤原文。给定开场输入后，运行入口 MUST 把流程推进到完成、挂起或失败三者之一，并返回该阶段。

#### Scenario: An opening message starts the assembled flow

- **WHEN** 调用方把装配结果和一条开场输入交给运行入口
- **THEN** 运行入口推进该流程，并返回完成后的阶段

### Requirement: Empty device log is one engine refusal

运行期间工具报告日志为空时，这一次尝试 MUST 作为引擎的一次驳回记下：结论为未通过，说明为该报告。驳回 MUST 消耗该步的一次重试。次数尚未用尽时，引擎 MUST 把该步退回待重做，并把这条说明交给执行者；次数用尽时，引擎 MUST 把该步与整次运行标为失败。运行入口 MUST NOT 在次数用尽前自行把该步标为失败。没有正在执行的步骤时，MUST 保持原阶段。

#### Scenario: Attempts remain after an empty log

- **WHEN** 当前步骤正在执行，重试次数尚未用尽，并且工具报告日志为空
- **THEN** 该步新增一条未通过结论，说明为日志为空，该步回到待重做，整次运行尚未失败

#### Scenario: The attempt budget is spent on empty logs

- **WHEN** 同一步连续因为日志为空被驳回，直到驳回次数达到该步上限
- **THEN** 该步与整次运行都为失败，结论条数等于该上限，最后一条说明为日志为空

### Requirement: A run can be saved and continued

运行入口 MUST 能导出当前运行的 `SOPRunState`。这份状态 MUST 只包含流程自身的输入、每一步的阶段、交付与历次结论。它 MUST NOT 包含执行者或验收者的对话上下文。用同一份已装配流程和导出的状态 MUST 能重建运行入口并继续步骤顺序。重建所使用的智能体上下文以调用方重新传入的角色为准，不从这份状态恢复。

#### Scenario: Saved state restores the flow without agent context

- **WHEN** 调用方导出一次尚未结束的运行状态，并用同一份装配结果与新的已启动角色重建运行入口
- **THEN** 步骤顺序、阶段、交付与历次结论与导出前一致，新角色不带有导出前的对话上下文

### Requirement: The manual entry loads one case file

手工运行入口 MUST 从命令行收到一个 YAML 路径；未提供路径时 MUST 拒绝运行并说明用法。根节点 MUST 是含 `title` 与 `steps` 的映射，或由这样的映射组成的非空列表。每条用例的 `title` MUST 作为该次流程名称。`steps` 中每一项的 `action` MUST 作为该步动作，`assert` MUST 作为该步要核对的结果，顺序与文件一致。文件中有多条用例时，入口 MUST 按文件顺序各跑一遍 SOP，后一条 MUST NOT 复用前一条的角色对话。文件不存在、根节点不是上述两种形状、列表为空、缺少 `title` / `steps` / `action` / `assert`，或任一步动作、结果为空时，MUST 拒绝运行，并且 MUST NOT 装配流程。每条用例的重试上限 MUST 为 2。开场输入不从该文件读取。

#### Scenario: One case file becomes the step list

- **WHEN** 调用方传入一份根为单条用例的 YAML，标题为「H6810 详情页开关测试」，且 `steps` 含两步，每步都有非空 `action` 与 `assert`
- **THEN** 流程名称等于该标题，两步的动作与结果按文件顺序装入，重试上限为 2

#### Scenario: Two cases run as two SOPs

- **WHEN** 调用方传入一份含两条用例的 YAML，标题依次为「甲」和「乙」
- **THEN** 按该顺序装配两份流程，名称分别为「甲」和「乙」，每份的重试上限都为 2

#### Scenario: A missing or unusable case file is refused

- **WHEN** 未提供路径，或路径不存在，或某步缺少 `action` 或 `assert`
- **THEN** 运行在装配之前结束，并且不产生可运行流程

### Requirement: A refused attempt stays on the same step until the budget is spent

验收结论为不通过时，若该步已用次数尚未达到装配时给出的上限，工作流 MUST 让同一步再试，并把驳回说明交给执行角色。次数达到上限时，工作流 MUST 把该步与整次运行标为失败，并且 MUST NOT 开始后续步骤。验收结论为通过时，工作流 MUST 结束该步并开始下一步（若存在）。

#### Scenario: The first refusal retries the same step

- **WHEN** 某步重试上限为 2，且第一次验收结论为不通过
- **THEN** 整次运行尚未失败，同一步进入下一次尝试，执行角色能看到该次驳回说明，下一步尚未开始

#### Scenario: The second refusal stops the run

- **WHEN** 同一步第二次验收结论仍为不通过
- **THEN** 该步与整次运行都为失败，文件中排在后面的步骤不会开始

### Requirement: The manual entry reports each case

全部用例结束后，手工入口 MUST 按文件顺序逐条输出该用例的 `title`，以及 PASS 或 FAIL。运行阶段为完成时 MUST 输出 PASS。运行阶段不是完成时 MUST 输出 FAIL，并在该标题下列出失败点。失败点 MUST 包含阶段为失败、或最后结论为不通过的步骤，并写出步序、动作和驳回说明。尚未开始的后续步骤 MUST NOT 算作失败点。没有这类步骤时，失败点 MUST 写出运行阶段。汇总末尾 MUST 给出全部用例的总耗时，以及合计的模型调用次数、输入 token、输出 token、缓存命中 token 和费用。

#### Scenario: One case fails and the next passes

- **WHEN** 第一条标题为「H6810 短卡片页开关测试」且未完成，失败步是第 2 步，驳回说明为「没看到样式栏」；第二条标题为「H6810 详情页亮度、颜色与场景模式测试」且已完成
- **THEN** 汇总先写出第一条标题和 FAIL，其下失败点含第 2 步与「没看到样式栏」；随后写出第二条标题和 PASS

#### Scenario: Totals follow the per-case results

- **WHEN** 全部用例已经跑完
- **THEN** 汇总在各条 PASS 或 FAIL 之后给出总耗时和合计用量与费用

### Requirement: Each step carries its own anchors and log evidence

步骤输入 SHALL 在「动作」与「要核对的结果」之外，允许携带两项可选的结构化补充：`anchor`（本步要去的页面、入口与目标元素）与 `log`（本步日志证据的型号、端口与关键词）。装载时 MUST 校验：`anchor` 只允许字符串键值且键名限于 `page` / `entry` / `target`；`log` 出现时 MUST 同时给出非空 `sku`、正整数 `port` 与至少一个非空关键词，关键词可以用 `keyword` 单个给出或 `keywords` 列表给出（最多 6 个，重复项表示该关键词要命中多次），两者 MUST NOT 同时出现；违反 MUST 拒绝装载并给出可读原因。注入时 MUST 只注入当前步：`anchor` MUST 只进入执行角色的步骤提示，`log` MUST 只进入验收角色的步骤提示；执行角色的提示 MUST NOT 出现 `log` 内容或该步要核对的结果，验收角色的提示 MUST NOT 出现 `action` 或 `anchor` 内容。缺少这两项时，该步的提示与既有行为完全一致。

#### Scenario: Anchors reach the executor only

- **WHEN** 某步给出 `anchor` 且没有 `log`，该步开始
- **THEN** 执行角色收到的提示里含页面与入口描述，且不含该步要核对的结果；验收角色收到的提示里不含页面与入口描述

#### Scenario: Log evidence reaches the verifier only

- **WHEN** 某步给出 `log`（`sku=H6810`、`port=7005`、`keyword=timer_configs_set_success`）
- **THEN** 验收角色收到的提示里含这三个字段，执行角色的提示里不含它们

#### Scenario: Multiple keywords are checked one by one

- **WHEN** 某步的 `log.keywords` 是 `[switch_on, lumi_set_success, lumi_set_success]`
- **THEN** 验收角色收到的提示按该顺序列出三个关键词，并写明「逐个查、同一关键词出现两次要命中两次、全部命中才算通过」

#### Scenario: A malformed log block is refused

- **WHEN** 某步给了 `log` 但缺 `keyword`，或 `port` 不是正整数
- **THEN** 装载失败并给出可读原因，不产生可运行流程

#### Scenario: Steps without the new fields keep working

- **WHEN** 用例的每一步都只有 `action` 与 `assert`
- **THEN** 装配与提示内容与本变更前一致，唯一差别是每步新建角色实例

### Requirement: 运行中收到停止信号即中断当前步骤

工作流 MUST 在每个事件边界检查调用方给出的停止信号。信号为真时工作流 MUST 立即结束当前步骤并以取消结束本次运行，MUST NOT 把被中断的步骤记成一次被驳回的尝试，MUST NOT 触发该步的重试，MUST NOT 继续推进后续步骤。

#### Scenario: 模型回复期间收到停止信号

- **WHEN** 某一步的执行角色正在流式回复，此时停止信号置位
- **THEN** 该回复结束后的下一个事件即停止，事件流里不再出现该步的第二次尝试

#### Scenario: 工具执行期间收到停止信号

- **WHEN** 某一步正在等待一次设备工具返回，此时停止信号置位
- **THEN** 该工具返回后立即停止，不再发起新的模型调用

#### Scenario: 未提供停止信号时行为不变

- **WHEN** 调用方没有给出停止信号
- **THEN** 工作流照常推进到预算用尽或步骤耗尽，行为与本次变更前一致

### Requirement: 单步中断只影响这一步并记为失败

工具抛出异常、或工具结果带 `evidence_missing=true` 时，工作流 MUST 只把**当前步骤**记为中断：MUST 记录中断类别与原因（异常类型、原文、涉及的工具名），MUST NOT 触发该步重试，MUST NOT 结束整条用例。工作流 MUST 继续执行后续步骤，并在整条用例跑完后判定用例结论。

被中断的步骤 MUST 记为 `FAIL`，并计入通过/失败统计：没有正常执行完不能算通过。该步 `FAIL` MUST 带中断标注，MUST NOT 只显示一个没有原因的失败。

中断原因 MUST 写明它属于哪一类，便于快速判断责任方：

- **执行层异常**（工具或事件流抛异常）：原因 MUST 含异常类型与涉及的工具名。
- **证据不可用**（日志为空、日志未盖满 5 秒、采集断流等环境问题）：原因 MUST 明确写「证据不可用」及缺失的是什么证据，MUST NOT 让人误以为设备或应用执行出错。

用例结论按既有口径为 `FAIL`，任务结果的原因 MUST 点名该步标题与中断类别。

#### Scenario: 工具抛异常后后续步骤继续

- **WHEN** 某条 4 步用例的第 2 步里，验收者调用的工具抛出异常
- **THEN** 第 2 步记为 `FAIL` 并带「异常中断」标注（含异常类型与工具名），第 3、4 步照常执行
- **AND** 用例结论为 `FAIL`，任务结果原因点名第 2 步

#### Scenario: 证据不可用按失败并说明是证据问题

- **WHEN** 工具返回 `FAIL` 且带 `evidence_missing=true`（例如日志窗口为空）
- **THEN** 该步记为 `FAIL`，中断类别为「日志中断」，原因写明「证据不可用：日志为空」
- **AND** 原因 MUST NOT 表述成设备或应用执行出错

#### Scenario: 中断发生在最后一步

- **WHEN** 最后一步被中断
- **THEN** 该步记为 `FAIL`，用例结论为 `FAIL`，原因含该步标题与中断类别

#### Scenario: 没有中断时行为不变

- **WHEN** 全部步骤都按正常判决完成
- **THEN** 用例结论与中断机制引入前一致

### Requirement: 失败原因汇总全部未通过步骤

任务结果的原因 MUST 汇总**全部**未通过的步骤：被中断的步骤与验收驳回到上限的步骤都要点名（第几步、标题、原因），MUST NOT 只写其中一类。同一处 MUST NOT 重复报两次。

#### Scenario: 原因同时点名中断与驳回

- **WHEN** 一条用例里第 7 步被中断、第 8 步验收驳回 2 次后判失败
- **THEN** 任务结果原因里既有第 7 步的中断类别与原因，也有第 8 步的驳回次数与驳回说明

### Requirement: SOP 任务角色携带并注册技能

工作流解析的执行侧、验收侧、队长与成员绑定 MUST 携带 `skills` 名单（缺省为空）。任务 runner 构造角色绑定时 MUST 把名单传给角色装配方；装配每个角色实例时 MUST 将名单中已注册技能的目录作为技能来源传给 `create_agent`，使模型提示词列出技能并可经 `Skill` 查看器读取全文。技能名未注册时 MUST 忽略该名字，MUST NOT 中断角色装配。验收侧 MUST 只注册其名单中的技能。管理员专属技能 MUST 只在任务创建者按平台口径属于管理员时注册，非管理员任务 MUST NOT 看到管理员技能。SOP 任务的工具 MUST 仍由角色工具配置与编排类型决定，技能声明的工具 MUST NOT 在本链路自动挂载。

#### Scenario: 发布版本中的技能到达角色

- **WHEN** 一条 SOP 任务记录的执行角色发布版本绑定含 `govee-home` 技能
- **THEN** 运行时执行角色工具包注册该技能
- **AND** 模型提示词可见 `govee-home` 并可用 `Skill` 查看器读取正文

#### Scenario: 实时绑定的技能到达角色

- **WHEN** 一条没有版本号的任务按实时配置解析，执行角色名片含 `govee-home`
- **THEN** 角色绑定携带 `govee-home` 并被注册

#### Scenario: 未选技能不注册技能查看器

- **WHEN** 角色技能名单为空
- **THEN** 创建的角色工具包没有技能查看器

#### Scenario: 管理员技能按任务创建者过滤

- **WHEN** 任务创建者不是管理员，而角色名单含管理员专属技能
- **THEN** 该技能不注册到角色工具包
- **AND** 平台技能与通用技能继续可用

#### Scenario: 技能声明的工具不进入任务角色

- **WHEN** 执行角色的技能名单含声明 `serial_log` 或 `device_pool` 工具域的技能
- **THEN** 任务角色仍只拥有其工具配置与编排类型允许的工具
- **AND** 不因技能声明额外挂载这些工具
