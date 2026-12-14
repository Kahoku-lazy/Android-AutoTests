# assistant-model-config-hardening Specification

## Purpose

为平台助手与模型配置后台建立一组安全与一致性不变量：受保护报告和一次性凭证只对授权用户开放，后台写操作原子且冲突可识别，模型配置部分更新按合并结果校验，对话运行/取消、事件循环、附件解码与评测落库都有明确边界。

## Requirements

### Requirement: 受保护报告与一次性凭证只对授权用户开放

日志 ticket 的签发接口 MUST 要求已登录用户，并 MUST 校验该用户对目标线程与助手的可见性；系统 MUST NOT 向匿名请求签发 ticket。报告读取 MUST 以 `REPORT_ROOT` 为唯一 containment 基准，`run`/`name` 含路径分隔符、`..` 或解析后不在根内的请求 MUST 被拒绝。报告读取 MUST 校验作者或可见性，不得只依赖随机标识。ticket 消费可以匿名，但 MUST 绑定该线程与该报告、一次性使用，并在过期、已用或不匹配时拒绝。

#### Scenario: 匿名请求不能换票

- **WHEN** 未登录客户端向 ticket 签发接口提交任意 `thread_id`/`report_id`
- **THEN** 系统返回 401/403
- **AND** 不产生可用 ticket

#### Scenario: 路径穿越不能读到报告

- **WHEN** 已登录用户请求 `run` 为 `..` 或 `name` 指向 `REPORT_ROOT` 之外的 HTML
- **THEN** 系统返回 404
- **AND** 不返回文件内容

#### Scenario: 非作者不能读别人的报告

- **WHEN** 可见该助手但不是该线程作者的用户请求报告
- **THEN** 系统拒绝并返回 404 或 403
- **AND** 报告内容不泄露

### Requirement: 一次性凭证必须有界且可清理

ticket MUST 在签发后 60 秒内有效，过期后 MUST 立即失效。系统 MUST 清理过期 ticket，并对未消费 ticket 设置硬上限，MUST NOT 让进程内 ticket 表无限增长。多 worker 部署下，ticket MUST 使用共享存储，或 MUST 明确声明并校验单进程约束，避免一个 worker 签发、另一个 worker 无法消费。

#### Scenario: 过期 ticket 被清理

- **WHEN** ticket 超过 60 秒未被消费
- **THEN** 再次使用被拒绝
- **AND** 过期记录不再占用登记表

#### Scenario: 未消费 ticket 不会无限增长

- **WHEN** 客户端连续签发大量 ticket 且从不消费
- **THEN** 未消费数量达到上限后，新签发被拒绝或旧记录被清理
- **AND** 进程内存不随请求数无限增长

### Requirement: 后台写操作必须原子且冲突可识别

助手编号生成、名片与工作流 revision、发布版本号、发布状态、评测评分与子项、评测套件与账单 MUST 在数据库事务或条件更新中完成，MUST NOT 出现“先读后写”的非原子窗口。并发创建或编辑冲突时，系统 MUST 返回 409/400 或按明确策略重试，MUST NOT 静默覆盖先写入的内容。`IntegrityError` MUST 区分助手编号碰撞与其他约束/外键错误，MUST NOT 把所有完整性错误都报成“编号冲突”。发布失败 MUST NOT 留下“有 release、目标仍 draft”的半成品；评测子项或套件明细失败 MUST NOT 留下没有明细的主记录。

#### Scenario: 并发创建只成功一个编号

- **WHEN** 两个请求同时为同一日创建助手且选中同一候选编号
- **THEN** 只有一个创建成功
- **AND** 另一个返回可识别的冲突或重试结果，而不是被误报为编号耗尽

#### Scenario: 旧 revision 保存被拒绝

- **WHEN** 两个编辑者用同一个 revision 先后保存同一名片或工作流
- **THEN** 后保存的请求返回 409
- **AND** 库中保留先保存的内容

#### Scenario: 发布失败不留半成品

- **WHEN** 发布过程中 release 写入成功但目标状态更新失败
- **THEN** 事务回滚，不留下孤立 release
- **AND** 目标仍保持原来的 draft/published 状态

#### Scenario: 评分子项失败不留孤儿

- **WHEN** 评分主记录已创建，但子项转换或插入失败
- **THEN** 主记录与子项一起回滚
- **AND** 列表接口看不到没有指标的评分

### Requirement: 模型配置部分更新必须校验合并结果

模型配置 PATCH MUST 先与已存记录合并，再按合并后的 `provider`、`api_key_env`、`model_kind`、`dimensions`、`base_url` 做跨字段校验。只改 `provider` 或只改 `api_key_env` 时，MUST 继续满足厂商与密钥环境变量的配对。`model_kind` 缺省时 MUST 使用已存 kind，MUST NOT 回落为 `chat`。从 embedding 切到 chat 时 MUST 校验 `base_url`；显式 `dimensions: null` MUST 能清空旧维度。discover 缺少 `provider` 或 `api_key_env` 时 MUST 返回 400，MUST NOT 抛未处理异常。

#### Scenario: 只改 provider 不能绕过配对

- **WHEN** 对 `api_key_env=DEEPSEEK_API_KEY` 的配置 PATCH `{"provider":"openai"}`
- **THEN** 请求被拒绝
- **AND** 库中 provider 与 key 仍保持匹配

#### Scenario: embedding 切 chat 必须带地址

- **WHEN** 对一条 `model_kind=embedding`、`base_url` 为空的配置 PATCH `{"model_kind":"chat"}`
- **THEN** 请求被拒绝并提示需要 API 地址
- **AND** 不持久化无地址的 chat 配置

#### Scenario: discover 缺字段返回 400

- **WHEN** 调用 discover 时缺少 `provider` 或 `api_key_env`
- **THEN** 返回 400 与可读原因
- **AND** 不返回 500

### Requirement: 对话运行必须单飞且取消不可回退

同一对话线程同一时刻 MUST 只允许一个运行中的 worker。发送消息 MUST 以条件更新原子占用运行态，占用失败 MUST 返回 409 或排队，MUST NOT 启动第二个 worker。取消 MUST 同时通知执行中的循环并写入取消状态；worker 结束时 MUST 用条件更新收口，MUST NOT 把已取消或已中断的线程回写成 done。

#### Scenario: 并发发送只启动一个 worker

- **WHEN** 同一线程已有运行中的一轮，又收到一条发送请求
- **THEN** 第二个请求被拒绝或排队
- **AND** 不会出现两个 worker 写同一报告目录

#### Scenario: 取消后终态不被回写

- **WHEN** 用户取消一轮，worker 随后正常结束
- **THEN** 线程状态保持 cancelled
- **AND** 不被改写成 done 或 interrupted

### Requirement: 事件循环必须单实例、可关闭、可超时

后台事件循环 MUST 在 `run_forever()` 真正开始后才对外报告就绪；并发请求 MUST NOT 创建第二个循环或覆盖已有循环。停止时 MUST 关闭循环及其 selector/默认执行器；提交任务 MUST 设置超时，循环停止或卡住时调用方 MUST 得到异常，MUST NOT 永久阻塞。

#### Scenario: 并发首次调用只创建一个循环

- **WHEN** 多个线程同时首次调用 `run_in_loop`
- **THEN** 只创建一个事件循环
- **AND** 没有循环被 orphan

#### Scenario: 循环停止后任务不会永久挂起

- **WHEN** 循环已停止或停止过程中提交任务
- **THEN** 调用在超时后抛错
- **AND** 线程不会永久阻塞

### Requirement: 附件与头像解码必须有界且认领原子

图片解码 MUST 设置像素/字节上限，MUST 捕获 `DecompressionBombError` 并转成可读的拒绝错误；缩略图与保存步骤 MUST 在同一错误转换范围内。附件认领 MUST 使用条件更新或行锁，MUST 保证一个附件只被一条消息认领。文件写入后数据库插入失败时 MUST 清理已写文件。

#### Scenario: 解压炸弹被拒绝

- **WHEN** 上传一张像素数超过上限的压缩图片
- **THEN** 返回可读的附件拒绝错误
- **AND** 不把整张图解码进内存

#### Scenario: 同一附件不能被两条消息认领

- **WHEN** 两个发送请求同时引用同一个待认领附件
- **THEN** 只有一个请求认领成功
- **AND** 另一个请求得到明确的冲突或附件不可用

#### Scenario: 插入失败不留孤儿文件

- **WHEN** 附件文件已写盘但数据库记录创建失败
- **THEN** 已写文件被删除
- **AND** 不留下无记录引用的文件

### Requirement: 评测与运行产物路径必须可信

评测、评分报告与运行产物的 `assistant_id`/`target_id` MUST 经过路径安全校验，MUST NOT 含路径分隔符或 `..`；读写路径 MUST 校验解析后仍在对应根目录内。评测运行 MUST 记录实际调用者作为 owner，MUST NOT 硬编码固定用户。交接产物缺失或超出候选窗口时，系统 MUST 持久化“不完整”状态或直接失败，MUST NOT 把部分评测当作完整结果保存。

#### Scenario: 评测标识不能穿越目录

- **WHEN** 调用方提交含 `/` 或 `..` 的 `target_id`/`assistant_id`
- **THEN** 请求被拒绝
- **AND** 不读取或写入根目录之外的文件

#### Scenario: 套件评测归属实际调用者

- **WHEN** 用户 A 触发一次套件评测
- **THEN** 评分记录的 owner 是 A
- **AND** 不是固定用户 1

#### Scenario: 缺失交接文本不被当成完整评测

- **WHEN** 指定的运行产物不存在或没有交接文本
- **THEN** 系统返回失败或保存不完整标记
- **AND** 不以“完整评分”展示
