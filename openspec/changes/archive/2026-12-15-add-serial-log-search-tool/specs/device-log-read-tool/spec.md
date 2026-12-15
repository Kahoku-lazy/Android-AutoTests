## REMOVED Requirements

### Requirement: 只读日志查询工具可被调用
**Reason**: `read_device_log` 已于 2026-10-19 随 `engines/agents/tools/tool_serial.py` 退役（`2026-10-19-check-device-log-capture-file`），`engines/agents` 又于 2026-11-17 整体退役；该工具在代码中已不存在，规格不应继续作契约。新的只读日志检索改由 `serial-log-search-tool` 承接。
**Migration**: 改用 `serial-log-search-tool` 的 `search_serial_log`（按 SKU / 端口 + 时间区间 + 正则检索，支持 lines / count / stats 三种模式）。

### Requirement: 按指定时间点查询
**Reason**: 上述工具不存在，本条描述的时间点查询语义无实现可挂。
**Migration**: 改用 `serial-log-search-tool` 的时间写法与区间检索（`start` / `end` / `span_seconds`），不再提供「指定时刻后一个跨度」的隐式口径。

### Requirement: 按指定端口查询
**Reason**: 同上，工具体已不存在。
**Migration**: 改用 `search_serial_log` 的 `port` 参数；端口未配置 / 已关闭监听的结论口径改由 `serial-log-search-tool` 的结论码表达。

### Requirement: 关键词过滤与功能点还原
**Reason**: 工具已删除，关键词还原功能点语义也随之无实现。
**Migration**: 改用 `search_serial_log` 的 `pattern` 正则检索；关键词 → 功能点对照表仍在串口日志模块维护，不再由该工具还原。

### Requirement: 同一时刻的日志合并为一条并按最新在上排序
**Reason**: 合并口径随 `read_device_log` 删除，现无读取实现产出该列表。
**Migration**: `serial-log-search-tool` 在 `mode=lines` 保留「同毫秒同来源合并、列表倒序」口径。

### Requirement: 时间范围内没有日志时明确说明
**Reason**: 工具已删除。
**Migration**: `serial-log-search-tool` 的 `no_match` / `no_coverage` 结论承接「查不到」与「无保留」两种情形，不再给含糊的「无日志」。

### Requirement: 日志查询工具的装配范围
**Reason**: 涉及的两个工具（`read_device_log` / `check_device_log`）均已不存在，装配范围无从谈起。
**Migration**: 新工具经技能 `serial-log-analysis` 勾选装配，不装配任务三角色。

### Requirement: 按关键词规则检查日志是否出现
**Reason**: `check_device_log` 随 `engines/agents` 退役，验收侧已不再具备该规则检查工具。
**Migration**: 无同义迁移；验收侧口径以 `ai-executor-log-check` 与任务验收流程为准。

### Requirement: 验收输入附当前关键词表
**Reason**: 该要求服务于 `check_device_log` 的验收提示词，工具已不存在。
**Migration**: 无迁移；关键词表继续在串口日志模块维护，供人工查阅。

### Requirement: 重复检查复用增量解析
**Reason**: 属于已删除工具的解析优化，实现已不存在。
**Migration**: 无迁移；`serial-log-search-tool` 以扫描行数与返回行数上限控制成本。

### Requirement: 窗口取不到证据时标注证据不可用
**Reason**: 属于已删除 `check_device_log` 的结论语义。
**Migration**: 无迁移；新工具以 `no_coverage` / `no_match` / `truncated` 区分「拿不到证据」与「没命中」。
